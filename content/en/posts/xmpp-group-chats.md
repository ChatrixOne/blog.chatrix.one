---
title:       "How to Create a Group Chat in Conversations"
date:        2026-12-17
description: "Make a private, encrypted group for family or friends in a few taps, add people, mute the noise, and learn when a public channel is the better choice."
image:       "/images/posts/xmpp-group-chats/card-en.jpg"
tags:        ["guide", "android", "conversations", "xmpp"]
---

Planning anything with four people over four separate chats gets messy fast. Someone misses a message, someone answers the wrong question, and by Saturday nobody knows if the trip is still on. A group chat puts everyone in one place.

In this guide we will create a private group called **Sunday Hikes**, add three friends, and look at the settings that matter. If you do not have Conversations yet, start with our guide [How to Install Conversations on Android](/en/posts/conversations-guide/) and come back here.

It takes about two minutes.

{{< welcome-bot >}}In Conversations, open the chat with the bot, tap the lock at the top and choose **Clear text**. If your account is older and you have already answered, you are ready to go.{{< /welcome-bot >}}

---

## Private Group or Public Channel?

Conversations offers two kinds of group chats, and it helps to know the difference before you start:

- A **private group** is for people you know: family, friends, a team. Only people you invite can join, members can see each other's addresses, and messages are end-to-end encrypted, just like your one-on-one chats.
- A **public channel** is open to anyone who knows its address. It is good for communities and support rooms. Messages there are not end-to-end encrypted, so treat a public channel like a public square and do not share anything private.

For a hike with friends we want a private group.

---

## Step 1 - Open the Group Menu

On the main screen tap **Start chat**. You will see your contacts. Now tap the **+** button at the bottom right. A small menu opens.

<div class="android-frame-wrap">
  <div class="android-frame">
    <div class="android-frame-screen">
      <img src="/images/posts/xmpp-group-chats/en-01-speed.webp" alt="The New chat screen with the plus menu open, showing Add contact, Create private group chat, Join public channel, Create public channel and Discover channels" loading="lazy">
    </div>
  </div>
  <div class="android-frame-caption">
    <span class="android-frame-step">1</span><br>
    Tap <strong>Create private group chat</strong>.
  </div>
</div>

---

## Step 2 - Give the Group a Name

Type a name everyone will recognise. You can change it later, so do not overthink it.

<div class="android-frame-wrap">
  <div class="android-frame">
    <div class="android-frame-screen">
      <img src="/images/posts/xmpp-group-chats/en-02-name.webp" alt="Create private group chat dialog with the name Sunday Hikes typed in" loading="lazy">
    </div>
  </div>
  <div class="android-frame-caption">
    <span class="android-frame-step">2</span><br>
    Enter the name and tap <strong>Choose participants</strong>.
  </div>
</div>

---

## Step 3 - Pick the People

Tap each person you want in the group. The selected ones get a grey background. Only people from your contact list are shown here, so if someone is missing, add them as a contact first.

<div class="android-frame-wrap">
  <div class="android-frame">
    <div class="android-frame-screen">
      <img src="/images/posts/xmpp-group-chats/en-03-pick.webp" alt="Choose participants screen with Elena, Georgi and Ivan selected and Petar not selected" loading="lazy">
    </div>
  </div>
  <div class="android-frame-caption">
    <span class="android-frame-step">3</span><br>
    Select your friends, then tap the green arrow.
  </div>
</div>

---

## Step 4 - Start Talking

That is it, the group is ready. Your friends get an invitation and can write as soon as they open their app. Notice the small lock next to every message. It means the message is encrypted. The server only passes it on and cannot read what it says.

<div class="android-frame-wrap">
  <div class="android-frame">
    <div class="android-frame-screen">
      <img src="/images/posts/xmpp-group-chats/en-04-chat.webp" alt="The Sunday Hikes group chat with messages from Ivan, Elena and Georgi and a reply from Maria, each with a lock icon" loading="lazy">
    </div>
  </div>
  <div class="android-frame-caption">
    <span class="android-frame-step">4</span><br>
    Everyone sees every message, and each one is encrypted.
  </div>
</div>

> The first time you write in a new group, Conversations may show a list of the members' public keys. Tap **Done** and the conversation starts. What these keys are and how to check them is a topic for its own post.

---

## Step 5 - Check the Group Details

Tap the group name at the top of the chat. Here you can change the name, set a group picture, see who is in the group and invite more people with **Invite**.

<div class="android-frame-wrap">
  <div class="android-frame">
    <div class="android-frame-screen">
      <img src="/images/posts/xmpp-group-chats/en-05-details.webp" alt="Group chat details for Sunday Hikes with a mountain picture, three participants and the Invite button" loading="lazy">
    </div>
  </div>
  <div class="android-frame-caption">
    <span class="android-frame-step">5</span><br>
    The group details. As the creator, you are the <strong>Owner</strong>.
  </div>
</div>

By default only owners can invite new people. If you want everyone to be able to add friends, tap the gear icon next to that line and change it.

---

## Step 6 - Tame the Notifications

A busy group can make your phone buzz all evening. In the group details, tap the bell icon and pick what suits you.

<div class="android-frame-wrap">
  <div class="android-frame">
    <div class="android-frame-screen">
      <img src="/images/posts/xmpp-group-chats/en-06-notify.webp" alt="Notification dialog with three options: Notify on all messages, Notify only when mentioned, Notifications disabled" loading="lazy">
    </div>
  </div>
  <div class="android-frame-caption">
    <span class="android-frame-step">6</span><br>
    <strong>Notify only when mentioned</strong> is a good middle ground.
  </div>
</div>

With **Notify only when mentioned** the phone stays quiet until someone writes your name. You still see all messages when you open the group.

---

## Step 7 - Joining a Public Channel

Someone sent you the address of a public channel? Open the same **+** menu from step 1 and tap **Join public channel**. Type the address, which looks like an email address, for example `name@conference.server.org`, and tap **Join**.

<div class="android-frame-wrap">
  <div class="android-frame">
    <div class="android-frame-screen">
      <img src="/images/posts/xmpp-group-chats/en-07-join.webp" alt="Join public channel dialog with an empty XMPP address field" loading="lazy">
    </div>
  </div>
  <div class="android-frame-caption">
    <span class="android-frame-step">7</span><br>
    Enter the channel address and tap <strong>Join</strong>.
  </div>
</div>

Do not know any channels yet? **Discover channels** in the same menu lets you search the public ones on the whole XMPP network.

---

## Good to Know

- **Your friends can be on other servers.** A private group on Chatrix.One works just as well with someone whose account is on another XMPP server. That is the whole idea of XMPP.
- **Leaving is easy.** Open the group, tap the three dots at the top right and choose **Archive chat**. Conversations leaves the group and removes it from your chat list.
- **History follows you.** If you use Conversations on a second device, the group and its messages show up there too.

---

*Tested with Conversations 2.21.5 from F-Droid on Android, December 2026. If your screens look a little different, the app has probably been updated, but the steps stay the same.*
