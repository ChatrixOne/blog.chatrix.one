---
title:       "Privacy in Chatrix.One: What the App Does and Does Not Do"
date:        2027-01-12
draft:       true
description: "No Google push, nothing sent without asking, private copying, Tor support and updates without Google Play: the privacy choices of Chatrix.One for Android and where to find them."
image:       "/images/posts/chatrix-one-privacy/card-en.jpg"
tags:        ["guide", "android", "chatrix-one", "privacy", "xmpp"]
---

Maria moved her family to Chatrix.One because she wanted their messages to stay theirs. End-to-end encryption takes care of what the messages say. But an app can still leak things in other ways: through Google's servers, through links, through the clipboard, through crash reports.

This guide shows what the Chatrix.One app for Android does about each of them, and where you find the switches. If the app is new to you, start with [Chatrix.One for Android: What's Different](/en/posts/chatrix-one-android/).

The pictures follow the theme of this site. To see the app in the other theme, switch it with the button at the top right.

It takes about five minutes to read.

---

## Step 1 - No Google Push, Your Own Connection

Most messengers wake your phone through Google's push service. Google then learns when you get a message and from which app. Chatrix.One does not use Google push at all. Like Conversations from F-Droid, it keeps its own connection to your server, and new messages come straight from there.

{{< feature shot="01-connection"
    alt="Settings, Notifications, with the explanation of Connection status notification at the bottom" >}}
Because of this connection, Android shows a permanent notification for the app. It is only a sign that the connection is open.

You can hide it safely. Open **Settings > Notifications** and tap **Connection status notification**. Android opens the page for this one notification, where you switch it off. Messages keep arriving, and you still get a warning if the connection fails.
{{< /feature >}}

---

## Step 2 - Nothing Leaves Without Asking

{{< feature shot="02-privacy" flip=true
    alt="Settings, Privacy, with the switches Link previews, Always use relays, Send crash reports and Check for updates, each with its explanation" >}}
Open **Settings > Privacy** and read the short texts. Three of them matter here:

- **Link previews** are off until you turn them on. When they are on, the websites of the links can see your IP address. More about them in [part 2](/en/posts/chatrix-one-voice-links/).
- **Send crash reports** never sends anything in the background. After a crash, the app shows you the report (app version, phone model, time and the error) and asks. It is sent only if you say yes.
- **Check for updates** reads one small file once a day. No personal data goes with it. More about it in step 5.
{{< /feature >}}

---

## Step 3 - Tor and .onion Accounts

{{< feature shot="03-tor"
    alt="Settings, Connection, with the switch Connect via Tor and its explanation" >}}
With **Settings > Connection > Connect via Tor**, all connections of the app go through the Tor network (you need the Orbot app for this). The same happens on its own when your account is on an .onion server.

Chatrix.One then makes no direct connections of its own either: link previews and the update check stay off, so they cannot give away your real IP address.
{{< /feature >}}

---

## Step 4 - Copied Text Stays Private

{{< feature shot="04-clipboard" flip=true
    alt="The chat with Ivan after copying a message: Android's small clipboard note at the bottom left shows dots instead of the text" >}}
On Android 13 and newer, everything you copy shows up for a moment in a small preview at the bottom of the screen. Chatrix.One marks copied messages as private, so the preview shows only dots.

Your messages do not pop up on the screen just because you copied them, for example while someone is looking at your phone.
{{< /feature >}}

---

## Step 5 - Updates Without Google Play

{{< feature shot="05-update"
    alt="The notification shade with the notification Chatrix.One 2.21.5-cx1.11 is available, Tap to open the download page" >}}
Chatrix.One is not in Google Play, so Google does not update it. Instead, once a day the app reads a small file on chatrix.eu with the number of the newest version. When there is a newer one, it shows a notification.

Nothing is downloaded or installed on its own, and no personal data is sent. A tap opens the download page on GitHub, and you decide.
{{< /feature >}}

The check stays off when you use Tor, and when you installed the app with Obtainium, F-Droid or another app store that takes care of updates itself. You can also turn it off with **Settings > Privacy > Check for updates**.

---

## Step 6 - Its Own Signing Key

Chatrix.One has its own name and its own signing key. Android installs an update only when it is signed with the same key, so nobody else can slip you a changed version of the app. It also means that Chatrix.One and Conversations can live on the same phone.

The full source code is on [GitHub](https://github.com/ChatrixOne/Chatrix.One-android), under the same free licence as Conversations (GPLv3). Anyone can check what the app does.

---

## Good to Know

- **Your messages are end-to-end encrypted.** The small lock next to a message means that the server only passes it on and cannot read it.
- **The server still sees some things.** To deliver a message, it has to know who sends it to whom and when. Reactions are small open notes too, as explained in [part 1](/en/posts/chatrix-one-gestures-reactions/). Almost every messenger works this way, and it is one more reason to pick a server you trust.
- **No ads, no tracking.** The app has none, and neither does chatrix.one.

---

*Tested with Chatrix.One 2.21.5-cx1.11 on Android 17, December 2026. If your screens look a little different, the app has probably been updated, but the steps stay the same.*
