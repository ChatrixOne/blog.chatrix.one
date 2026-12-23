---
title:       "Gestures and Reactions in Chatrix.One"
date:        2026-12-29
draft:       true
description: "Answer with one swipe: react to, quote and copy messages in Chatrix.One for Android, choose your own gestures and get a notification when someone reacts."
image:       "/images/posts/chatrix-one-gestures-reactions/card-en.jpg"
tags:        ["guide", "android", "chatrix-one", "xmpp"]
---

Ivan sends a message about the Sunday hike. Maria wants to say "great!" without typing a word, and she wants to answer one question from an older message. In most apps that means a long press, a menu and a few more taps. In Chatrix.One a swipe is enough.

This guide shows all the quick gestures of the Chatrix.One app for Android, how to change them, and how reactions work. If the app is new to you, start with [Chatrix.One for Android: What's Different](/en/posts/chatrix-one-android/) and come back here.

The pictures follow the theme of this site. To see the app in the other theme, switch it with the button at the top right.

It takes about three minutes.

---

## Step 1 - Swipe Right to React

{{< feature shot="01-swipe-right"
    alt="A short animation: Maria swipes Ivan's message to the right and a thumbs-up appears under it" >}}
Put your finger on a message and move it to the right. The message gets a thumbs-up, and your contact sees it right away. Swipe again and the reaction goes away.

Start the swipe in the middle of the screen. Near the edges, Android uses the swipe to go back.
{{< /feature >}}

---

## Step 2 - Swipe Left to Quote

{{< feature shot="02-swipe-left" flip=true
    alt="A short animation: Maria swipes Ivan's question to the left, it appears as a quote in the message box and the keyboard opens" >}}
Move a message to the left and it lands in your message box as a quote, with the keyboard already open. Write your answer under it and send.

This way your contact knows exactly which message you are answering, even when the chat has moved on.
{{< /feature >}}

---

## Step 3 - Double Tap to Copy

{{< feature shot="03-doubletap"
    alt="The chat with Ivan after a double tap: at the bottom left, Android's small clipboard note shows dots instead of the copied text" >}}
Tap a message twice, quickly, and its text is copied. Android shows a small note in the bottom left corner.

The dots instead of the text are on purpose. Chatrix.One marks copied messages as private, so Android 13 and newer do not show them in the clipboard preview, where someone looking over your shoulder could read them.
{{< /feature >}}

> A double tap on a link, a picture or a button still opens it, as before. Nothing is copied on top.

---

## Step 4 - Choose Your Own Gestures

Open **Settings > Interface** and scroll down to **Message gestures**. Here you see what each gesture does right now.

{{< feature shot="04-gestures" flip=true
    alt="Settings, Interface, section Message gestures: swipe left Quote, swipe right React with quick emoji, double tap Copy text, quick reaction emoji a thumbs-up" >}}
There are three gestures: **Swipe left on a message**, **Swipe right on a message** and **Double-tap on a message**. Under each one you see its current action.
{{< /feature >}}

{{< feature shot="05-actions"
    alt="The window Swipe right on a message with six choices: Quote, React with quick emoji, Copy text, Edit my message, Share with, Do nothing" >}}
Tap a gesture to change it. Each one can:

- quote the message,
- react with the quick emoji,
- copy the text,
- edit your own message (for a quick typo fix),
- share the message with another chat or app,
- or do nothing at all.
{{< /feature >}}

---

## Step 5 - Pick Your Quick Emoji

{{< feature shot="06-quick-emoji" flip=true
    alt="The emoji picker for the quick reaction, with the categories on top and the smileys below" >}}
The quick emoji is the one a swipe sends. By default it is a thumbs-up.

Tap **Quick reaction emoji** in the same section and pick any emoji you like, a heart for example. From then on, every swipe sends that one.
{{< /feature >}}

---

## Step 6 - Hold for More Emojis

{{< feature shot="07-longpress"
    alt="The menu after a long press on Ivan's message: seven emojis on top, a round button with three dots and one with a keyboard, and below them Share with, Copy and Quote" >}}
Press and hold a message. A small menu opens with seven emojis on top: thumbs up, thumbs down, heart, laughing, surprised, sad and folded hands.

The round button with three dots opens all emojis. The one with the keyboard lets you type any emoji from your keyboard. Below them are the usual actions, like **Copy** and **Quote**.
{{< /feature >}}

---

## Step 7 - See the Reactions

{{< feature shot="09-row" flip=true
    alt="Maria's message Perfect, see you at 8 with a row of seven emoji reactions from Ivan under it" >}}
Reactions sit in one row under the message, and your own are always part of it.

When there are more reactions than fit in the row, it ends with **+N**. Tap it to see all of them, and tap the small arrow at the end to fold the row again.
{{< /feature >}}

---

## Step 8 - Get a Notification for Reactions

By default, reactions arrive quietly: you see them when you open the chat. If you want to know right away, turn on the notifications for them.

{{< feature shot="10-notify-settings"
    alt="Settings, Notifications, with Notify on reactions turned on, Sound for reactions turned off, and the Connection status notification below them" >}}
Open **Settings > Notifications** and turn on **Notify on reactions**. This is the default for all chats.

**Sound for reactions** adds a sound. Without it, the notifications arrive silently.
{{< /feature >}}

{{< feature shot="11-chat-menu" flip=true
    alt="The menu of the chat with Ivan, More options: Disable notifications, Notify on reactions with a tick box, Pin to top and Chat background" >}}
Want reaction notifications only for one chat, or for all chats except one? Open the chat, tap the three dots at the top right, then **More options**, and tick or untick **Notify on reactions**.
{{< /feature >}}

{{< feature shot="08-notification"
    alt="The notification shade with a notification from Ivan: Ivan reacted with five emojis and +2 to Maria's message" >}}
The notification shows who reacted, with which emojis and to which message.

All reactions in one chat come together in one notification, with at most five emojis and **+N** for the rest. A burst of emojis stays one notification and one sound.
{{< /feature >}}

---

## Good to Know

- **Reactions work with other apps.** Chatrix.One uses the XMPP standard for reactions, so friends with Conversations and other apps that support reactions see them too.
- **Reactions are not encrypted like messages.** Your messages are end-to-end encrypted, but a reaction is sent as a small open note: the server can see which emoji you sent to which message, though not what the message says. This is how XMPP reactions work today, in Conversations too.
- **Your gestures stay on your phone.** The gesture settings are saved in the app on this phone. On a second phone you choose them again.

---

*Tested with Chatrix.One 2.21.5-cx1.11 on Android 17, December 2026. If your screens look a little different, the app has probably been updated, but the steps stay the same.*
