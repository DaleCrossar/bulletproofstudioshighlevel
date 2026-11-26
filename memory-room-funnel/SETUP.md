# The Memory Room: story call ad funnel

Three pages that replace the Facebook instant form with a journey on your own site:

| Step | File | Suggested page path | What happens | Tracking fired on the page |
|---|---|---|---|---|
| 1 | `1-landing-page.html` | `/story-call` | Landing page with the two-step lead form, including the call-back time preference | `PageView`, then `Lead` when the form is accepted |
| 2 | `2-book-your-slot.html` | `/story-call-book` | "Would you like to book your time slot just now?" with the calendar pre-filled, or "No thanks, just call me" | `PageView` |
| 3 | `3-call-booked.html` | `/story-call-booked` | Confirmation after a booking | `PageView`, then `Schedule` (once per booking) |

The pages use the styles, cookie banner, Meta Pixel (`24983660184648954`) and GA4 that are already in the site-wide tracking code on thememoryroomexperience.co.uk. Build them as pages in that same GHL site so they inherit all of it. Menu names below may differ slightly in your GHL account.

## 1. Add the contact custom fields

Settings > Custom Fields > Add Field (single line text is fine for all of them):

- Story for
- Filming timeline
- Filming location
- Call-back time
- Call-back days

Optional, for reporting: UTM source, UTM campaign, UTM content, Lead event ID.

## 2. Build the workflow that receives the form

1. Automation > Workflows > Create workflow > Start from scratch.
2. Trigger: **Inbound Webhook**. Copy the webhook URL it gives you.
3. Open `1-landing-page.html`, find `PASTE_GHL_INBOUND_WEBHOOK_URL_HERE` near the bottom and replace it with that URL.
4. Publish page 1 (step 3 below), then send one test enquiry through the live form. Back in the trigger, click **Fetch sample requests / mapping reference** and pick that test, so GHL knows the field names.
5. Add action **Create Contact** and map:

   | Contact field | Webhook value |
   |---|---|
   | First name | `first_name` |
   | Last name | `last_name` |
   | Email | `email` |
   | Phone | `phone` |
   | Story for | `story_for` |
   | Filming timeline | `filming_timeline` |
   | Filming location | `filming_location` |
   | Call-back time | `callback_time` |
   | Call-back days | `callback_days` |
   | Source | `source` |

6. Add a tag such as `story-call-lead`, then continue your automation from here: an internal notification or task for whoever makes the calls (include Call-back time and Call-back days in it), the confirmation text or email to the lead, and your follow-up sequence.
7. To stop the "we'll call you" follow-ups for people who do book a slot, add a second workflow triggered by **Customer booked appointment** on the story call calendar that removes them from this one.

The form also sends `utm_source`, `utm_medium`, `utm_campaign`, `utm_content`, `utm_term`, `fbclid`, `fbp`, `fbc`, `event_id`, `page_url`, `user_agent` and `submitted_at`. Map any you want to keep.

## 3. Create the three pages

For each file: Sites > your website > add a page with the path in the table above > add one **Custom Code** element > paste the whole file > save and publish. Leave the page header and footer off, the code includes its own.

If you choose different paths, update `NEXT_PAGE` in page 1 and the redirect in step 4 to match.

## 4. Point the calendar at the booked page

Calendars > the free story call calendar (the one already on `/book-a-call`) > Forms & Payment > Confirmation page > **Redirect to URL**:

```
https://thememoryroomexperience.co.uk/story-call-booked
```

This is what makes the `Schedule` event fire. It will also count bookings made from `/book-a-call`. If you want ad bookings counted separately, duplicate the calendar, set the redirect only on the copy, and put the copy's link in `CALENDAR_URL` in page 2.

## 5. Change the ads in Meta

- Campaign objective **Leads**, conversion location **Website** (not Instant forms).
- Pixel: The Memory Room pixel. Conversion event: **Lead**.
- Destination URL: `https://thememoryroomexperience.co.uk/story-call`
- Once you are getting roughly 50 booked calls a week, test a copy of the ad set optimised for **Schedule** instead.
- Events Manager > the pixel > Settings > turn on **Automatic advanced matching**. Because the form now sits on your own page, Meta can match the name, email and phone it sees there.

## 6. Test before spending

1. Open `/story-call`, click **Accept** on the cookie banner.
2. Events Manager > Test events > enter the page URL and open it from there.
3. Send the form: you should see `Lead`. Book a slot: you should see `Schedule` on the booked page.
4. Check the contact appeared in GHL with the call-back preference filled in.

To look at page 1 before the webhook is connected, add `?preview=1` to its address. Without that, an unconnected form shows an error rather than quietly losing the enquiry.

## Good to know

- **Cookie consent.** The pixel only loads after a visitor clicks Accept, the same as the rest of the site. Visitors who decline still become contacts in GHL, they just are not reported to Meta from the browser.
- **Recovering those conversions (optional).** In the workflow from step 2, add GHL's **Facebook Conversions API** action for a `Lead` event and pass `event_id` as the event ID plus `fbp` and `fbc`. Meta then de-duplicates it against the browser event. Take advice on consent before sending events for people who declined cookies.
- **No personal details in page addresses.** The lead's details are passed to the calendar frame directly, never in the URL of your own pages, so they are not sent to Meta or Google by accident.
- **Spam.** The form has a hidden trap field for bots and checks for a UK phone number.
