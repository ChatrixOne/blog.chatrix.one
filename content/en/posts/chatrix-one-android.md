---
title:       "Chatrix.One for Android: What's Different"
date:        2026-12-22
description: "A tour of the Chatrix.One app for Android: quick gestures, reactions, voice messages, link previews and privacy defaults, in light and dark."
image:       "/images/posts/chatrix-one-android/card-en.jpg"
tags:        ["chatrix-one", "android", "xmpp"]
---

Maria likes her chats fast. She wants to answer with a quick thumbs-up, quote a message with one swipe and not dig through menus. She also wants her messages to stay private. Chatrix.One for Android gives her all of this.

Chatrix.One for Android is built on Conversations, the XMPP app by Daniel Gultsch, and adds a small set of changes that make life easier for the users of the Bulgarian XMPP server chatrix.one. It is free, open source and works with any XMPP server. It installs next to Conversations, so you can try it without giving anything up.

The pictures follow the theme of this site. To see the app in the other theme, use the sun/moon switch at the top right.

{{< feature shot="01-chats" title="Familiar from the first minute"
    alt="The chat list with the group Sunday Hikes and the chats with Ivan, Elena, Georgi and Petar, each with the last message and a picture, or the first letter of the name if there is no picture" >}}
Your chats are sorted by the latest message, with pictures of your contacts and groups and a green badge for what you have not read yet. If you used Conversations before, you will feel at home: everything you know is still in the same place.
{{< /feature >}}

---

## First Start

{{< feature shot="02-welcome" flip=true title="A welcome screen that needs no explanation"
    alt="The Chatrix.One welcome screen with a language button, the logo and three buttons: Create a Chatrix.One account, I already have an account and Use another XMPP provider" >}}
The first screen asks one simple question: do you already have an account? **Create a Chatrix.One account** opens the sign-up page on chatrix.one. **I already have an account** goes straight to the login. **Use another XMPP provider** is there for everyone else.

The button at the top changes the app's language right away, before you even log in. And if you sign up on the website, the page that confirms your new account has a button **Open Chatrix.One**. It opens the app with your new address filled in, so you only type your password.
{{< /feature >}}

{{< feature shot="03-look" title="Soft colours, easy on the eyes"
    alt="The group chat Sunday Hikes with two hiking photos, short messages from Georgi, Ivan and Elena and Maria's answer in a green bubble" >}}
The app takes its look from the chatrix.one website: your own messages in green, everything else on cards in soft colours. It switches between the light and the dark theme together with your phone. Even the status bar is in the brand: the Chatrix.One logo shows that the app is connected and turns grey when the connection is lost.

The small lock next to each message means that the message is encrypted. The server only passes it on and cannot read what it says.
{{< /feature >}}

---

## Chatting Faster

{{< feature shot="04-swipe" flip=true title="Swipe to react or to quote"
    alt="A short animation: Maria swipes Ivan's message to the right and a thumbs-up appears under it" >}}
Swipe a message to the right and it gets a thumbs-up. Swipe it to the left to quote it in your answer. A double tap copies the text.

You can change all three gestures, and the quick emoji, in **Settings > Interface > Message gestures**. Each gesture can also share the message, edit your own message or do nothing.
{{< /feature >}}

{{< feature shot="05-longpress" title="Seven emojis, one tap away"
    alt="The menu after a long press on a message: seven emojis on top, buttons for more emojis and the keyboard, and the actions Share with, Copy and Quote" >}}
Press and hold a message and a small menu opens with seven quick reactions on top. The two round buttons below them open every emoji there is, or your keyboard.

All the usual actions, like **Copy** and **Quote**, are still in the same menu.
{{< /feature >}}

{{< feature shot="06-row" flip=true title="Reactions in one tidy row"
    alt="Maria's message Perfect, see you at 8 with a row of six emoji reactions under it" >}}
Reactions sit in a single row under the message, and your own are always part of it. When there are more than fit, the row ends with **+N**.
{{< /feature >}}

{{< feature shot="07-notify" title="Know when someone reacts"
    alt="The notification shade with a notification from Ivan: Ivan reacted with six emojis to Maria's message" >}}
Want to know when someone reacts to your message? Turn on **Notify on reactions** in **Settings > Notifications**. Each chat can change this in its own menu. It is off by default.

All reactions in one chat come together in one notification, so a burst of emojis does not set off an avalanche of notifications.
{{< /feature >}}

{{< feature shot="08-ticks" flip=true title="Delivered or read?"
    alt="Maria's messages to Ivan: an older one with bold green ticks, the line Ivan has read up to this point, and the newest one with grey ticks" >}}
Two grey ticks mean that the message has reached the other phone. Bold green ticks mean that it has been read, and a small note shows how far your contact has read.

In a private group, a message counts as read only when everyone has read it.
{{< /feature >}}

---

## Voice, Links and Pictures

{{< feature shot="09-voice" title="Voice messages at your speed"
    alt="A voice message from Ivan shown as a sound wave, 12 seconds long, with a speed button set to 1.5x" >}}
Voice messages show their sound as a wave, so you can see the pauses and jump to any part of it.

The small button in the corner changes the speed: **1×**, **1.5×** or **2×**. This way, it takes you less time to listen to voice messages from a friend who talks slowly.
{{< /feature >}}

{{< feature shot="10-link" flip=true title="Link previews, when you want them"
    alt="A message from Elena with a link and a preview card under it that shows the title of the blog post and blog.chatrix.one" >}}
Turn on **Link previews** in **Settings > Privacy**, and links from your contacts get a card with the page title and picture.

They are off by default for a good reason: to make the card, the app opens the link, so the website can see your IP address. With Tor they always stay off.
{{< /feature >}}

{{< feature shot="11-background" title="Your own chat background"
    alt="The chat with Georgi with a photo of a mountain lake as its background" >}}
Pick a background for each chat in its menu (**More options > Chat background**): the soft Chatrix.One glow, a plain one, or one of your own photos. The default for all chats is in **Settings > Interface**.

In the dark theme the photo is dimmed, so the messages stay easy to read.
{{< /feature >}}

---

## Calls

{{< feature shot="12-call" flip=true title="A call you will not miss"
    alt="A short animation of an incoming call from Ivan, with a green ring pulsing around his picture" >}}
When someone calls you, a green ring pulses around their picture.

On Android 14 and newer, apps from outside Google Play lose the right to show a call over the locked screen, again after every update. Chatrix.One notices this and asks you once, so a call can still wake up your phone.
{{< /feature >}}

---

## Privacy and Updates

{{< feature shot="13-privacy" title="Private by default"
    alt="The Privacy settings with the switches Invites from strangers, Link previews, Always use relays and Send crash reports, with their explanations" >}}
Chatrix.One does not use Google push. It keeps its own connection to the server, so no Google service learns when you get a message. Because of this connection, Android shows a permanent notification; you can hide it safely in **Settings > Notifications**.

Text that you copy from a chat is marked as private, so Android 13 and newer do not show it in the clipboard preview. Crash reports are never sent on their own. After a crash, the app shows you the report and asks first.
{{< /feature >}}

**Updates without Google Play.** Once a day, the app checks chatrix.eu for a newer version and shows a notification when there is one. Nothing is downloaded or installed on its own, and no personal data is sent. A tap opens the download page. With Tor, or when you installed the app with Obtainium, F-Droid or another app store, the check stays off.

{{< feature shot="15-language" flip=true title="Your language, in the app"
    alt="The Language window with a short note about the translations and a list of languages, English selected" >}}
Choose the app's language in **Settings > Interface > Language**, no matter which language your phone uses. On Android 12 and older, the notifications follow your choice too.

The texts that Chatrix.One adds were written in English and Bulgarian. The other languages were translated automatically, so a few words may sound a little unusual.
{{< /feature >}}

---

## Easier for Everyone

Chatrix.One pays attention to people who see less well or use a screen reader:

- With TalkBack, the small icons next to a message are read aloud: sent, delivered, read, encrypted, edited.
- Text on green buttons and bubbles has a contrast of at least 4.5:1, the level recommended for readable text.
- The quick reaction emojis are 48 dp tall, the size Android recommends for a fingertip.
- With large system fonts nothing gets cut off: the emojis stay in their circles, and buttons that do not fit side by side move to their own line.

---

## Moving Over from Conversations

Chatrix.One has its own name and its own signing key, so both apps can live on the same phone. To move your accounts and chats, make a backup in Conversations (**Settings > Backup & Restore**). Then open the menu on the Chatrix.One welcome screen and choose **Restore backup**.

---

## Download

Chatrix.One is on GitHub, together with its source code: [github.com/ChatrixOne/Chatrix.One-android/releases](https://github.com/ChatrixOne/Chatrix.One-android/releases). Download the APK of the latest release and open it on your phone. Each release has two files: **arm64** fits almost every phone from the last ten years, **universal** is for all other, older devices.

### Automatic Updates with Obtainium

[Obtainium](https://obtainium.imranr.dev/) installs apps straight from GitHub and keeps them up to date. To add Chatrix.One:

1. Install Obtainium from its website or from F-Droid and open it.
2. Tap **Add App**.
3. In the **App Source URL** field, paste `https://github.com/ChatrixOne/Chatrix.One-android` and tap **Add**.
4. When Obtainium asks which file to use, pick the one that ends in **arm64.apk**.
5. Tap **Install** and allow Obtainium to install apps when Android asks.

From now on, Obtainium tells you when a new version comes out and installs it with one tap. Chatrix.One sees that Obtainium installed it, so its own update check stays off and you get only one notification.

A big thank you to Daniel Gultsch and everyone who works on Conversations. Chatrix.One would not exist without them.

---

*Tested with Chatrix.One 2.21.5-cx1.11 on Android 17, December 2026. If your screens look a little different, the app has probably been updated, but the features stay the same.*
