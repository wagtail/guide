import { readFileSync } from 'node:fs';
import vm from 'node:vm';
import { describe, it } from 'node:test';
import assert from 'node:assert/strict';

const workerSource = readFileSync(
  new URL('caching-worker.js', import.meta.url),
  'utf8',
);

/**
 * Minimal mocks for the Cloudflare Workers runtime surface used by the worker.
 * The Cache API methods record their calls so tests can assert what was stored.
 */
function makeEnvironment({ originResponse } = {}) {
  const stored = new Map();
  const fetchCalls = [];
  const cache = {
    match: async (request) => stored.get(request.url)?.clone(),
    put: async (request, response) => {
      stored.set(request.url, response);
    },
  };
  const eventListeners = { fetch: [] };

  const context = {
    caches: { default: cache },
    fetch: async (request) => {
      fetchCalls.push(request.url);
      return originResponse;
    },
    addEventListener: (type, handler) => {
      eventListeners[type].push(handler);
    },
    Request,
    Response,
    Headers,
    URL,
    console,
  };
  vm.createContext(context);
  vm.runInContext(workerSource, context);

  const handler = eventListeners.fetch[0];

  return {
    fetchCalls,
    async run({ url, headers = {} } = {}) {
      const waitUntilPromises = [];
      let responsePromise;
      handler({
        request: new Request(url, { headers }),
        waitUntil: (promise) => waitUntilPromises.push(promise),
        respondWith: (value) => {
          responsePromise = value;
        },
      });
      const response = await responsePromise;
      await Promise.all(waitUntilPromises);
      return response;
    },
    stored,
  };
}

function publicResponse(headers = {}) {
  return new Response('body', { status: 200, headers });
}

describe('caching worker', () => {
  it('stores cachable public responses in the cache', async () => {
    const env = makeEnvironment({ originResponse: publicResponse() });

    const response = await env.run({ url: 'https://example.com/' });
    const cached = await env.run({ url: 'https://example.com/' });

    assert.strictEqual(response.status, 200);
    assert.strictEqual(await cached.text(), await response.text());
    assert.strictEqual(env.stored.size, 1);
    assert.deepStrictEqual(env.fetchCalls, ['https://example.com/']);
  });

  it('never stores private responses and refetches from the origin', async () => {
    const env = makeEnvironment({
      originResponse: publicResponse({ 'Cache-Control': 'private' }),
    });

    const first = await env.run({ url: 'https://example.com/private/' });
    const second = await env.run({ url: 'https://example.com/private/' });

    assert.strictEqual(first.status, 200);
    assert.strictEqual(second.status, 200);
    assert.strictEqual(env.stored.size, 0);
    assert.deepStrictEqual(env.fetchCalls, [
      'https://example.com/private/',
      'https://example.com/private/',
    ]);
  });

  it('never stores no-store responses and refetches from the origin', async () => {
    const env = makeEnvironment({
      originResponse: publicResponse({
        'Cache-Control': 'max-age=3600, No-Store',
      }),
    });

    await env.run({ url: 'https://example.com/no-store/' });
    await env.run({ url: 'https://example.com/no-store/' });

    assert.strictEqual(env.stored.size, 0);
    assert.strictEqual(env.fetchCalls.length, 2);
  });

  it('never stores responses with a qualified private directive and refetches', async () => {
    const env = makeEnvironment({
      originResponse: publicResponse({
        'Cache-Control': ' max-age=3600 ,  Private="X-User,X-Role" ',
      }),
    });

    await env.run({ url: 'https://example.com/qualified-private/' });
    await env.run({ url: 'https://example.com/qualified-private/' });

    assert.strictEqual(env.stored.size, 0);
    assert.deepStrictEqual(env.fetchCalls, [
      'https://example.com/qualified-private/',
      'https://example.com/qualified-private/',
    ]);
  });

  it('ignores directive-like text inside quoted arguments', async () => {
    const env = makeEnvironment({
      originResponse: publicResponse({
        'Cache-Control': String.raw`public, extension="escaped\", private, no-store, text"`,
      }),
    });

    await env.run({ url: 'https://example.com/' });

    assert.strictEqual(env.stored.size, 1);
  });

  it('does not store responses with non-cachable status codes', async () => {
    const env = makeEnvironment({
      originResponse: new Response('oops', { status: 404 }),
    });

    const response = await env.run({ url: 'https://example.com/missing/' });

    assert.strictEqual(response.status, 404);
    assert.strictEqual(env.stored.size, 0);
  });

  it('returns responses directly from the origin when a private cookie is set', async () => {
    const env = makeEnvironment({
      originResponse: publicResponse(),
    });

    await env.run({
      url: 'https://example.com/',
      headers: { Cookie: 'sessionid=abc' },
    });

    assert.deepStrictEqual(env.fetchCalls, ['https://example.com/']);
    assert.strictEqual(env.stored.size, 0);
  });
});
