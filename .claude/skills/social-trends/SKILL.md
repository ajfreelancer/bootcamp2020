---
name: social-trends
description: Find what is getting views right now on Instagram, Facebook, YouTube and TikTok for roofing and home building, and turn it into Arkivon video ideas. Use before planning new videos, or when Omar asks what is trending, how to get more views or followers, or why a post did well or badly.
---

# Social trends for Arkivon

Goal: more views and followers for @arkivongroupltd by using formats that work now. Borrow the format, never the footage, music, script or voice of another account.

## 1. Look at our own numbers first
With Supermetrics, if it is connected: last 30 days for Instagram (ds_id IGI) and Facebook (ds_id FB). For each video: views, average watch time, shares, saves, follows. List the best 3 and worst 3. Our own results beat any blog.

If Supermetrics offers public data for other Instagram, Facebook or YouTube accounts, use it for 5 to 10 UK roofers and builders. Compare each video with that account's usual views.

## 2. Look outside
Run 4 to 6 web searches, with the current month and year in each:
- Instagram Reels trends this week
- roofing or builder videos that went viral
- UK roofer or builder on TikTok and YouTube Shorts
- the topic we plan next (for example "flat roof puddle shorts views")
- changes to Instagram ranking or AI label rules

Then get real YouTube numbers with the script next to this file. It needs www.youtube.com to be reachable:

    python3 youtube.py --month "roofing shorts" "roof leak shorts" "slate roof shorts" "gutter shorts" "roofer uk shorts"
    python3 youtube.py --year  (same searches)

`--month` shows what is new, `--year` shows the formats that go big. Without the script, use web search and say so.

Open other useful pages too. Instagram and Facebook load, but show no videos or numbers without a login. Do not log in, use a private viewer, or get round a block. Say that you could not see them.

## 3. Judge what you find
Keep a trend only if all of these are true:
- There is a real view number and a date in the last 60 days. Write both down with the link.
- It fits a roof or building tip a London homeowner can use.
- We can make it with our own photos, 3D or AI scenes.
- It needs no copied clip, no trending song we have no business licence for, and no false claim.

Marketing blogs often repeat each other. Mark a claim "one blog only" when that is all there is.

## 4. Turn it into videos
For each idea give: hook on screen (6 words or fewer), first picture, voice script (55 to 75 words), last line, and the trend it uses.

House rules:
- Roofing first. One niche and one useful tip in each video.
- Male British voice, natural, made with `social-videos/cinematic/voice.py`. It must not pretend to be Omar.
- The first picture shows the problem or the finished result. No logo or greeting at the start.
- Every picture shows what the voice is saying at that moment. No filler shots.
- Give people a reason to send it on ("Send this to a neighbour") or to save it.
- No "made with AI" text on the video. Turn on the platform's AI label when posting.
- No prices, client names, full addresses, or claims about reviews, guarantees, accreditations, VAT or Gas Safe. Never offer phone calls.

## 5. Report to Omar
Short, simple words, answer first: up to 3 trends worth using (number, date, link), the video idea for each, and what you could not see. Never promise views.
Add the findings to `social-videos/trends.md` with the date.
