---
title:       "Voice Messages, Link Previews and Chat Backgrounds in Chatrix.One"
date:        2027-01-05
draft:       true
description: "Record and speed up voice messages, turn on link previews without giving away more than you want, and give each chat its own background in Chatrix.One for Android."
image:       "/images/posts/chatrix-one-voice-links/card-en.jpg"
tags:        ["guide", "android", "chatrix-one", "xmpp"]
---

Ivan does not like typing. When he has something to say, he sends a voice message, and when he finds something interesting, he sends a link. Maria likes both, as long as she can listen quickly and preview the link before she opens it.

This guide shows three things in the Chatrix.One app for Android: voice messages, link previews and chat backgrounds. If the app is new to you, start with [Chatrix.One for Android: What's Different](/en/posts/chatrix-one-android/).

The pictures follow the theme of this site. To see the app in the other theme, use the sun/moon switch at the top right.

This post takes about four minutes to read.

---

## Step 1 - Record a Voice Message

{{< feature shot="01-record"
    alt="The chat with Ivan with the recording window on top: a running timer and the buttons Cancel and Send" >}}
When the message box is empty, the button next to it is a microphone. Tap it and the recording starts right away. Speak, then tap **Send**. Changed your mind? **Cancel** throws the recording away.

The voice message is end-to-end encrypted, like your text messages. The first time, Android asks whether Chatrix.One may use the microphone.
{{< /feature >}}

---

## Step 2 - Listen at Your Speed

{{< feature shot="02-speed" flip=true
    alt="Ivan's voice message shown as a sound wave, 12 seconds long, with the speed button set to 2x" >}}
Every voice message shows its sound as a wave, so you can see at a glance how long it is and where the pauses are. Tap the play button to listen. While it plays, tap or drag along the wave to jump to another part.

The small button in the corner changes the speed: **1×**, **1.5×** or **2×**. The app remembers your choice for all voice messages. This way, it takes you less time to listen to voice messages from a friend who talks slowly.
{{< /feature >}}

---

## Step 3 - Turn On Link Previews

{{< feature shot="04-link-setting"
    alt="Settings, Privacy, with the switch Link previews turned on and its explanation" >}}
Link previews are off by default. To turn them on, open **Settings > Privacy** and switch on **Link previews**.

Read the short text under the switch before you do. To make a preview, your phone loads the page itself when you open the chat. This way, the website can see your IP address, even if you never tap the link.
{{< /feature >}}

> With Tor or a proxy, link previews always stay off, whatever the switch says.

---

## Step 4 - Small and Large Cards

{{< feature shot="03-links" flip=true
    alt="Two messages from Elena with links: the blog link gets a small card with the title and blog.chatrix.one, the chatrix.one link a large card with a wide picture" >}}
From now on, links in your chats get a card with the page title and the website. When the page offers a wide picture, the card becomes large, with the picture on top. YouTube and Vimeo links get the video picture.

Tap the card and the link opens, just like a tap on the link itself.
{{< /feature >}}

What the app does to keep previews safe:

- **Only links from people you know.** Your own links and links from your contacts, also in group chats. A link from a stranger gets no card.
- **Only the first https link** of a message, and only to public addresses. The app never opens addresses from your home network or the phone itself, so a link cannot be used to look around in your network.
- **The real website name.** The line under the title always shows the website that a tap opens, so a page cannot pretend to be another site.
- **Fetched once.** Each link is read once and kept in the app's private storage. Turn previews off and that storage is deleted.

---

## Step 5 - A Background for One Chat

Open the chat, tap the three dots at the top right, then **More options > Chat background**.

{{< feature shot="05-bg-menu"
    alt="The window Chat background with four choices: Default (from settings), Chatrix.One glow, Plain and My own picture" >}}
You have four choices:

- **Default (from settings)**: the same as all other chats,
- **Chatrix.One glow**: the soft green glow you know from the app,
- **Plain**: one soft colour,
- **My own picture...**: one of your photos.
{{< /feature >}}

{{< feature shot="06-bg-photo" flip=true
    alt="The chat with Georgi with a photo of a mountain lake as its background" >}}
With **My own picture...** Android's photo picker opens. Chatrix.One gets only the one photo you pick, not your whole gallery.

In the dark theme the photo is dimmed, so the messages stay easy to read.
{{< /feature >}}

{{< feature shot="07-bg-plain"
    alt="The chat with Elena with a plain background and the two link cards" >}}
**Plain** is the simplest choice: no glow, no picture, only the colour of the theme.
{{< /feature >}}

---

## Step 6 - The Default for All Chats

The background of every chat that uses **Default (from settings)** is set in **Settings > Interface > Chat background**. Choose the glow, plain or your own picture there, and every such chat follows. A chat with its own background keeps it.

---

## Good to Know

- **Voice messages work with other apps.** They are normal audio files, so friends with Conversations or another XMPP app can listen to them too. The wave and the speed button are extras of Chatrix.One.
- **Turning previews off deletes what was saved.** The cards disappear from your chats and no old previews stay on your phone.
- **Backgrounds stay on your phone.** Your chat backgrounds are never sent to anyone. Your contacts see their own.

---

*Tested with Chatrix.One 2.21.5-cx1.11 on Android 17, December 2026. If your screens look a little different, the app has probably been updated, but the steps stay the same.*
