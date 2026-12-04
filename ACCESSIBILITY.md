# Accessibility

The Wagtail user guide exists to help everyone who uses Wagtail, including people with disabilities and people who rely on assistive technologies. We want the guide’s website, and this repository’s contributor experience, to be readable, navigable and usable by all.

This page describes our accessibility priorities, the environments we support, our known limitations, and how to report barriers. For Wagtail’s accessibility work as a whole, see [wagtail.org/accessibility](https://wagtail.org/accessibility/).

## Priorities and goals

We follow Wagtail’s organisation-wide accessibility targets: [WCAG 2.2](https://www.w3.org/TR/WCAG22/) level AA and [ATAG 2.0](https://www.w3.org/TR/ATAG20/) level AA. These are targets that guide our work; they are not claims of verified conformance. The guide website has not yet undergone a formal accessibility audit of its own.

Within the guide, our priorities are:

- Readers can find, navigate and read all guidance with the keyboard alone, with a visible focus indicator.
- Content works well when zoomed, magnified or read aloud, and in right-to-left languages.
- The guide documents Wagtail’s own accessibility features, such as the [accessibility features of the editing interface](https://guide.wagtail.org/en/concepts/accessibility-features/) and the [content checks](https://guide.wagtail.org/en/reference/content-checks/) system, so editors can publish accessible content.

## Supported environments

The guide website supports the [same browsers as Wagtail](https://guide.wagtail.org/en/reference/browser-compatibility/).

We aim to test with, and support:

- Keyboard-only navigation.
- [NVDA](https://www.nvaccess.org/download/) on Windows with Firefox ESR, and [VoiceOver](https://support.apple.com/en-gb/guide/voiceover-guide/welcome/web) on macOS with Safari.
- [VoiceOver on iOS](https://support.apple.com/en-gb/guide/iphone/iph3e2e415f/ios) and [TalkBack](https://support.google.com/accessibility/android/answer/6283677?hl=en-GB) on Android.
- Screen magnification with Windows Magnifier and macOS Zoom.
- Voice control and dictation on Windows and macOS.
- [Windows contrast themes](https://support.microsoft.com/en-us/windows/change-color-contrast-in-windows-fedc744c-90ac-69df-aed5-c8a90125e696).
- Multiple languages: the guide aims to be available in as many languages as Wagtail itself. Translations are in progress, and only a few pages are published in languages other than English so far.
- Right-to-left languages such as Arabic and Hebrew; layout and styling changes must work in both LTR and RTL.

## Known limitations

- The guide website has not had a formal, published accessibility audit of its own. Until it does, this page makes no conformance claims.
- The Wagtail admin interface, which the guide is built with and documents, has known accessibility issues. These are tracked in the Wagtail project’s [WCAG & ATAG issues backlog](https://github.com/orgs/wagtail/projects/9/views/1) and published in Wagtail’s [ATAG 2.0 audit report](https://wagtail.org/accessibility/atag-audit/) and [Accessibility Conformance Reports](https://wagtail.org/accessibility/acr/).
- Automated accessibility checks are not yet part of the guide’s CI pipeline; adding them is planned (#549).

## Reporting barriers

If something in the guide gets in your way, please tell us.

1. [Open an issue](https://github.com/wagtail/guide/issues):

2. Include, when possible:
   - What you were trying to do and what went wrong.
   - The page URL.
   - Steps to reproduce
   - Your operating system, browser, and assistive technology (with versions).
   - A screen recording or screenshot, if you're comfortable sharing one.

If you prefer, you can also reach us in the `#accessibility` channel of the [Wagtail Slack workspace](https://github.com/wagtail/wagtail/wiki/Slack).

## Response process

Accessibility reports are triaged with the `accessibility` label. We aim to:

- acknowledge every report,
- reproduce the barrier and follow up in the issue,
- consult Wagtail’s [accessibility team](https://github.com/wagtail/wagtail/wiki/Accessibility-team) where needed,
- let you know when a fix is released, so you can confirm it works for you.

## Contributor expectations

For changes that affect the guide’s interface, we expect:

- Every interactive element is reachable and operable with the keyboard alone, with a visible focus indicator.
- Valid, semantic HTML, with ARIA used sparingly where HTML alone is not enough.
- Styles use logical properties, so the layout works in both LTR and RTL (see [Contributing](CONTRIBUTING.md)).
- A quick check with the keyboard, and where possible a screen reader or [Axe](https://github.com/dequelabs/axe-core), before opening a pull request.
- Pull requests mention which browsers and assistive technologies were tested.

## Ownership

This page is maintained by the guide maintainers, together with Wagtail’s [accessibility team](https://github.com/wagtail/wagtail/wiki/Accessibility-team). We review it as the guide’s accessibility practices mature, and whenever Wagtail’s targets or audits change.
