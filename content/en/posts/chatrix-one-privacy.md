---
title:       "Privacy in Chatrix.One: What the App Does and Doesn't Do"
date:        2027-01-12
draft:       true
description: "No Google push, crash reports only with your permission, private copying, Tor support and updates without Google Play: the privacy choices in Chatrix.One for Android."
image:       "/images/posts/chatrix-one-privacy/card-en.jpg"
tags:        ["guide", "android", "chatrix-one", "privacy", "xmpp"]
---

Maria moved her family to Chatrix.One because she wanted their messages to stay theirs. End-to-end encryption protects the contents of their messages. But an app can expose information in other ways too: through Google's servers, when opening links, via the clipboard, or through crash reports.

This guide explains how the Chatrix.One app for Android handles each of these situations and where to find the settings. If you're new to the app, start with [Chatrix.One for Android: What's Different](/en/posts/chatrix-one-android/).

The pictures follow the theme of this site. To see the app in the other theme, use the sun/moon switch at the top right.

This post takes about five minutes to read.

---

## Step 1 - No Google Push, Just Your Own Connection

Most messaging apps use Google's push notification service to wake your phone when a new message arrives. This means Google can learn when you receive a message and which app it came from.

Chatrix.One doesn't use Google push notifications at all. Like Conversations from F-Droid, it keeps its own connection to your server, and new messages arrive directly, with no third party involved.

{{< feature shot="01-connection"
    alt="Settings, Notifications, with the explanation of Connection status notification at the bottom" >}}
Because the app keeps this connection open, Android displays a permanent notification. It only tells you that the connection is active.

You can safely hide it. Open **Settings > Notifications** and tap **Connection status notification**. Android opens the settings for this one notification, where you can turn it off.

Your messages will continue to arrive as usual, and you'll still receive a warning if the connection fails.
{{< /feature >}}

---

## Step 2 - You Decide What Is Sent

{{< feature shot="02-privacy" flip=true
    alt="Settings, Privacy, with the switches Link previews, Always use relays, Send crash reports and Check for updates, each with its explanation" >}}
Open **Settings > Privacy** and take a look at the explanation under each option. Three of them matter most here:

- **Link previews** are off by default. If you turn them on, the websites linked in your chats can see your IP address. Learn more in [part 2](/en/posts/chatrix-one-voice-links/).
- **Send crash reports** never sends anything in the background. After a crash, the app shows you the report (app version, phone model, time and error details) and asks whether you want to send it. Nothing is sent unless you agree.
- **Check for updates** looks at one small file on chatrix.eu once a day to see whether there is a newer version. The app sends no personal data, but like any website, chatrix.eu sees your IP address. More about this in step 5.
{{< /feature >}}

---

## Step 3 - Tor Support and .onion Accounts

{{< feature shot="03-tor"
    alt="Settings, Connection, with the switch Connect via Tor and its explanation" >}}
Turn on **Settings > Connection > Connect via Tor** to route all connections of the app through the Tor network. You'll need the Orbot app for this. The app also uses Tor automatically when your account is on an .onion server.

Chatrix.One then avoids direct connections that could expose your real IP address. Link previews and update checks are turned off as well, so they cannot bypass Tor.
{{< /feature >}}

---

## Step 4 - Copied Messages Stay Private

{{< feature shot="04-clipboard" flip=true
    alt="The chat with Ivan after copying a message: Android's small clipboard note at the bottom left shows dots instead of the text" >}}
On Android 13 and newer, copied text appears for a moment in a small preview at the bottom of the screen. Chatrix.One marks copied messages as private, so Android displays only dots instead of the text.

Your messages won't suddenly appear on the screen just because you've copied them, even if someone happens to be looking at your phone.
{{< /feature >}}

---

## Step 5 - Updates Without Google Play

{{< feature shot="05-update"
    alt="The notification shade with the notification Chatrix.One 2.21.5-cx1.11 is available, Tap to open the download page" >}}
Chatrix.One isn't available on Google Play, so Google Play doesn't manage its updates. Instead, the app checks a small file on chatrix.eu once a day to find out which version is the newest. If there is a newer one, it shows a notification.

Nothing is downloaded or installed automatically. The app sends no personal data, but chatrix.eu sees your IP address, as with any visit to a website. Tapping the notification opens the download page on GitHub, where you decide whether to download the update.
{{< /feature >}}

This is what the file [version.json](https://chatrix.eu/download/version.json) contains as of December 2026:

```json
{
  "versionCode": 4218811,
  "versionName": "2.21.5-cx1.11",
  "url": "https://github.com/ChatrixOne/Chatrix.One-android/releases"
}
```

The app compares `versionCode` with the number of the installed version, and `versionName` is the name you see in the notification.

The update check is off when you use Tor, or when the app was installed through Obtainium, F-Droid or another app store that manages updates itself. You can also turn it off under **Settings > Privacy > Check for updates**.

---

## Step 6 - Its Own Signing Key

Chatrix.One has its own app identity and signing key. Android only accepts updates signed with the same key as the installed app. This helps prevent someone from passing off a modified version as a real update.

Having its own identity also means that Chatrix.One and Conversations can be installed side by side on the same phone.

The complete source code is on [GitHub](https://github.com/ChatrixOne/Chatrix.One-android), under the same free software licence as Conversations: GPLv3. Anyone can inspect the code and verify what the app does.

---

## Good to Know

- **Your messages are end-to-end encrypted.** The small lock icon next to a message shows that its contents are encrypted. The server simply passes the message along and cannot read it.
- **Your server can still see some information.** To deliver messages, it needs to know who is communicating with whom and when. Reactions are not end-to-end encrypted, so the server can see them too, as explained in [part 1](/en/posts/chatrix-one-gestures-reactions/). This is how almost all messaging services work, and it's another good reason to choose a server you trust.
- **No ads, no tracking.** The Chatrix.One app has none, and neither does the website <https://chatrix.one>.

---

*Tested with Chatrix.One 2.21.5-cx1.11 on Android 17, December 2026. If your screens look a little different, the app has probably been updated, but the steps stay the same.*
