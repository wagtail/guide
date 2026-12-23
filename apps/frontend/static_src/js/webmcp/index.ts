import type { Feedback, FeedbackResponse, SearchResult } from '../api-types';
import { getCsrfToken } from '../csrf-token';

interface ToolInputs {
  search_docs: { query: string; limit?: number };
  submit_page_feedback: { feedback: Feedback; comment?: string };
  fetch_page_markdown: Record<string, never>;
  fetch_llms_index: Record<string, never>;
}

export type WebMcpTool = {
  [Name in keyof ToolInputs]: {
    name: Name;
    description: string;
    annotations?: { readOnlyHint?: boolean; consequentialHint?: boolean };
    inputSchema: {
      type: 'object';
      properties: Record<
        string,
        { type: 'string' | 'integer'; description: string; enum?: string[] }
      >;
      required?: (keyof ToolInputs[Name])[];
    };
    execute: (input: ToolInputs[Name]) => Promise<unknown>;
    signal: AbortSignal;
  };
}[keyof ToolInputs];

interface ModelContext {
  registerTool(tool: WebMcpTool): void | Promise<void>;
}

declare global {
  interface Document {
    modelContext?: ModelContext;
  }

  interface Navigator {
    modelContext?: ModelContext;
  }
}

/**
 * Register WebMCP tools so AI agents can search the docs and submit
 * feedback. See https://webmachinelearning.github.io/webmcp/
 *
 * @returns {Promise<void>}
 */
export const initWebMcp = async (searchJsonUrl: string) => {
  // Older Chrome builds expose the API on navigator instead of document.
  const modelContext = document.modelContext ?? navigator.modelContext;

  if (!modelContext) {
    console.debug('WebMCP modelContext API not available');
    return;
  }

  const controller = new AbortController();
  // Traditional multi-page site: unregister tools when the page goes away.
  document.addEventListener('pagehide', () => controller.abort(), {
    once: true,
  });

  const requestOptions = { signal: controller.signal };

  const register = (tool: WebMcpTool) => {
    if (
      tool.name === 'submit_page_feedback' &&
      !document.querySelector('[data-feedback-container]')
    )
      return;
    return modelContext.registerTool(tool);
  };

  try {
    await Promise.all([
      register({
        name: 'search_docs',
        description:
          'Search the Wagtail documentation. Returns a list of matching pages with title, description, URL and parent section.',
        annotations: { readOnlyHint: true },
        inputSchema: {
          type: 'object',
          properties: {
            query: {
              type: 'string',
              description: 'Search query',
            },
            limit: {
              type: 'integer',
              description:
                'Maximum number of results to return (defaults to 10)',
            },
          },
          required: ['query'],
        },
        execute: async ({ query, limit }) => {
          const searchUrl = `${searchJsonUrl}?${new URLSearchParams({ query })}`;

          try {
            const response = await fetch(searchUrl);
            const results: SearchResult[] = await response.json();
            return results.slice(0, limit || 10);
          } catch (err) {
            return `Search failed: ${err instanceof Error ? err.message : String(err)}`;
          }
        },
        ...requestOptions,
      }),
      register({
        name: 'submit_page_feedback',
        description:
          'Submit feedback about the current documentation page. Use after reading a page, or when the user says a page was helpful/unhelpful.',
        // Feedback changes stored state, but is not a significant or irreversible action.
        annotations: { readOnlyHint: false, consequentialHint: false },
        inputSchema: {
          type: 'object',
          properties: {
            feedback: {
              type: 'string',
              enum: ['happy', 'unhappy'],
              description:
                'Whether the page was helpful (happy) or unhelpful (unhappy)',
            },
            comment: {
              type: 'string',
              description: 'Optional additional feedback text',
            },
          },
          required: ['feedback'],
        },
        execute: async ({ feedback, comment }) => {
          try {
            const response = await fetch(window.location.pathname, {
              method: 'POST',
              body: JSON.stringify({ feedback }),
              headers: {
                'X-CSRFToken': String(getCsrfToken()),
                'Content-type': 'application/json; charset=UTF-8',
              },
            });
            if (!response.ok) throw new Error(`HTTP ${response.status}`);
            const data: FeedbackResponse = await response.json();

            if (comment) {
              if (!data.token)
                throw new Error('Feedback response is missing a token');
              const commentResponse = await fetch(window.location.pathname, {
                method: 'POST',
                body: JSON.stringify({
                  token: data.token,
                  feedback_text: comment,
                }),
                headers: {
                  'X-CSRFToken': String(getCsrfToken()),
                  'Content-type': 'application/json; charset=UTF-8',
                },
              });
              if (!commentResponse.ok) {
                return `Feedback (${feedback}) submitted. Saving the comment failed (HTTP ${commentResponse.status}).`;
              }
            }

            return `Feedback (${feedback}) submitted for this page.`;
          } catch (err) {
            return `Feedback submission failed: ${err instanceof Error ? err.message : String(err)}`;
          }
        },
        ...requestOptions,
      }),
      register({
        name: 'fetch_page_markdown',
        description:
          "Fetch the current page's content as Markdown, a cleaner representation for LLM consumption than the HTML. Only works when the current page has a Markdown representation.",
        annotations: { readOnlyHint: true },
        inputSchema: {
          type: 'object',
          properties: {},
        },
        execute: async () => {
          const url = document.querySelector<HTMLLinkElement>(
            'link[rel="alternate"][type^="text/markdown"]',
          )?.href;

          if (!url) {
            return 'This page has no Markdown version.';
          }

          try {
            const response = await fetch(url);
            const markdown = await response.text();
            const tokens = response.headers.get('x-markdown-tokens');
            return {
              url,
              markdown,
              ...(tokens !== null && { tokens: parseInt(tokens, 10) }),
            };
          } catch (err) {
            return `Markdown fetch failed: ${err instanceof Error ? err.message : String(err)}`;
          }
        },
        ...requestOptions,
      }),
      register({
        name: 'fetch_llms_index',
        description:
          "Fetch the site's llms.txt index, listing all documentation pages with their URLs and descriptions.",
        annotations: { readOnlyHint: true },
        inputSchema: {
          type: 'object',
          properties: {},
        },
        execute: async () => {
          const url =
            document.querySelector<HTMLLinkElement>(
              'link[rel="index"][type="text/markdown"]',
            )?.href ?? `${window.location.origin}/llms.txt`;

          try {
            const response = await fetch(url);
            return { url, markdown: await response.text() };
          } catch (err) {
            return `llms.txt fetch failed: ${err instanceof Error ? err.message : String(err)}`;
          }
        },
        ...requestOptions,
      }),
    ]);
  } catch (err) {
    console.debug('WebMCP tool registration failed', err);
  }
};
