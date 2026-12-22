---
title: 'Scheduled publishing'
description: 'Schedule pages and snippets to go live at a specific date and time, and manage scheduled content revisions.'
last_modified: '2026-10-05'
---

Page URL: https://guide.wagtail.org/en/concepts/scheduled-publishing/

# Scheduled publishing

You can schedule new and existing pages to go live at a future date and time. You can also schedule [snippets](https://guide.wagtail.org/en/how-to-guides/manage-snippets/) if your site supports it.

## Scheduling content updates

1. Open the page in the Edit screen (see [Manage pages](https://guide.wagtail.org/en/how-to-guides/manage-pages/)).
2. Open the **Status** side panel and select **Set schedule**. If the page already has a schedule, select **Edit schedule**.
3. Enter a future date and time in the _Go live date/time_ field, then select **Save schedule**.
4. From the page actions, select **Schedule to publish**. In older versions of Wagtail, select **Publish**. Saving the schedule or saving a draft only stores your settings. You need publishing permission to activate the schedule.

A page listing shows _Scheduled_ if the page is waiting to go live, or _Live + scheduled_ if a version is already live. In the latter case, the current version stays live until the scheduled version is published.

### Cancel scheduled publishing

1. Open **History** from the top of the Edit screen.
2. Find the scheduled revision and check its go-live date and time.
3. Select **Unschedule** for that revision and confirm with **Yes, unschedule**.

Publishing another revision of the page immediately cancels the existing schedule. Scheduling another revision replaces it.

## Scheduled unpublishing

In addition to scheduling a page to be published, it is also possible to schedule a page to be unpublished by setting the _expire at_ field. However, unlike with publishing, the unpublishing schedule is applied to the live page instance rather than a specific revision. This means that any change to the _expire at_ field will only be effective once the associated revision is published (i.e. when the changes are applied to the live instance). To illustrate:

- Scheduled unpublishing is done by setting the _expire at_ field of the page and clicking _Publish_. If the _go-live at_ field is also set, then the unpublishing schedule will only be applied after the revision goes live.
- Consider a live page that is scheduled to be unpublished on e.g. 14 June. Then sometime before the schedule, consider that a new revision is scheduled to be published on a date that’s **earlier** than the unpublishing schedule, e.g. 9 June. When the new revision goes live on 9 June, the _expire at_ field contained in the new revision will replace the existing unpublishing schedule. This means:
  - If the new revision contains a different _expire at_ field (e.g. 17 June), the new revision will go live on 9 June and the page will not be unpublished on 14 June but will be unpublished on 17 June.
  - If the new revision has the _expire at_ field unset, the new revision will go live on 9 June and the unpublishing schedule will be unset, thus the page will not be unpublished.
- Consider another live page that is scheduled to be unpublished on e.g. 14 June. Then sometime before the schedule, consider that a new revision is scheduled to be published on a date that’s **later** than the unpublishing schedule, e.g. 21 June. The new revision will not take effect until it goes live on 21 June, so the page will still be unpublished on 14 June. This means:
  - If the new revision contains a different _expire at_ field (e.g. 25 June), the page will be unpublished on 14 June, the new revision will go live on 21 June and the page will be unpublished again on 25 June.
  - If the new revision has the _expire at_ field unset, the page will be unpublished on 14 June and the new revision will go live on 21 June.

Once a page expires, its [page status](https://guide.wagtail.org/en/concepts/page-status/) in the CMS changes to "Expired".

## Scheduling frequency

For scheduling to work, developers must have set up the [publish_scheduled](https://docs.wagtail.org/en/stable/reference/management_commands.html#publish-scheduled) management command. This can be run every hour, or every 15 minutes, or at any other interval depending on the needs of the website.
