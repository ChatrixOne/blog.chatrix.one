---
title: "Dino on Linux: Encrypted Chat and Calls from Your Computer"
date: 2026-05-27
lastmod: 2026-12-25
description: "Install the Dino chat app on Linux, create a free XMPP account on Chatrix.One, send your first encrypted message and call a friend. A step-by-step guide with screenshots, no terminal needed."
tags: ["linux", "xmpp", "dino", "privacy", "chat", "tutorial"]
image: "/images/posts/dino-tutorial/card.jpg"
---

Ivan works from home on a Linux computer. His headphones are plugged into it, while his phone often rings in the other room. It is more convenient for him to write and talk to his friends from the computer.

Dino is a free, open-source chat app for Linux that offers both: encrypted messages, and voice and video calls. It works with XMPP (Jabber), so Ivan's friends can use a different app, for example Conversations on their phones.

In this guide we will install Dino, create an account on Chatrix.One, a free Bulgarian XMPP server, send the first encrypted message and make a call. You will not need a phone number or a terminal. It takes about ten minutes.

---

## Step 1 - Install Dino

Open the app store of your distribution. On Linux Mint it is called **Software Manager**. Search for **dino** and choose the app with the dinosaur and the word **Flathub**.

{{< figure src="/images/posts/dino-tutorial/02-search-for-dino.png" alt="Two results in Software Manager: Dino-im with a box icon, and Dino with a dinosaur icon and the word Flathub" caption="<strong>Dino-im</strong> is the package of the distribution itself, and is often an older version." >}}

Click **Install**. When you see the **Launch** button, Dino is installed. Click it.

> If your app store does not have Flathub, see [how to add it](https://flathub.org/setup).

---

## Step 2 - Create an Account

On Dino's first screen, click **Set up account**. If you already have an XMPP account, go straight to Step 3.

1. Click **Create account**.
2. In the field **Or specify a server address**, type `chatrix.one` and click **Next**.
3. Click **Open website**. The registration continues in your browser.

{{< figure src="/images/posts/dino-tutorial/06-choose-server.png" alt="The Create account window in Dino with a list of servers and chatrix.one in the address field" caption="You can choose any server that accepts new accounts. You will be able to write to your friends either way." >}}

On the website, tick **I am human** and click **Continue**. By doing this you agree to the [Chatrix.One rules](https://docs.chatrix.one/en/terms/), so read them first. Then click **Select** under **Dino**.

> **Using a VPN or Tor?** Turn it off while you create the account. The rules do not allow registration from such addresses, because almost all spam bots come from there, and your account may be suspended.

Finally, choose a username and a password, and click **Submit**.

{{< figure src="/images/posts/dino-tutorial/10-registration-form.png" alt="The Chatrix.One registration form with the username dino and a hidden password" caption="The username becomes part of your address, for example ivan@chatrix.one." >}}

> **Keep your password in a safe place** before you close the page. You did not give an email or a phone number, so the password is the only proof that the account is yours. If you forget it, you will have to create a new account.

---

## Step 3 - Log In

Go back to Dino. Click the arrow at the top left, then **Sign in instead**.

Type your full address and click **Login**. Dino then asks for your password. Type it and click **Login** again.

{{< figure src="/images/posts/dino-tutorial/13-enter-password.png" alt="The Sign in window in Dino with the address dino@chatrix.one and a hidden password" caption="The eye button shows the password, so you can check that you typed it correctly." >}}

When you see **All set up!**, click **Finish**.

---

## Step 4 - Answer the Welcome Bot

This step is only for new Chatrix.One accounts. In the chat list, look for the message from `welcome@chatrix.one`.

{{< welcome-bot >}}Dino turns encryption on by default. Open the chat with the bot, click the lock at the bottom right and choose **Unencrypted**.{{< /welcome-bot >}}

{{< figure src="/images/posts/dino-tutorial/16-welcome-message-content.png" alt="A message with useful links from chatrix.one in Dino, a closed lock at the bottom right and red text under the message field" caption="This message is from the server itself and needs no answer. The red text means that Dino cannot send an encrypted message to this address." >}}

This changes only the chat with the bot. All your other chats stay encrypted.

---

## Step 5 - Send Your First Message

Click the **+** button at the top left and choose **Start Conversation**. Type your friend's address and click **Start**.

{{< figure src="/images/posts/dino-tutorial/23-start-conversation.png" alt="The Start Conversation window in Dino with the address gajim@chatrix.one" caption="Your friend can be on any XMPP server, not only on Chatrix.One." >}}

If a **Send request** button appears above the chat, click it. Once your friend accepts, you will see when they are online.

Before you write your message, look at the lock at the bottom right. When it is closed, the chat is end-to-end encrypted and only you and your friend can read it.

{{< figure src="/images/posts/dino-tutorial/24-chat-window.png" alt="A chat in Dino with a photo, emoji and a small lock next to the encrypted messages" caption="Every encrypted message has a small lock, and the phone icon for calls is at the top right." >}}

> **Do you see red text saying that the contact does not support OMEMO?** Dino will not send your message unencrypted without you knowing. Ask your friend to turn on encryption in their app. In Gajim, for example, [it is off by default](/en/posts/gajim-tutorial/).

If you want to know what encryption protects and what it does not, read [XMPP encryption explained](/en/posts/xmpp-encryption-explained/).

---

## Step 6 - Make a Call from Your Computer

Open the chat with your friend and click the **phone icon** at the top right. Choose **Audio call** or **Video call**.

{{< figure src="/images/posts/dino-tutorial/25-call-menu.png" alt="A chat in Dino with the phone icon menu open: Audio call and Video call" caption="An audio call needs only a microphone. Headphones with a built-in one are enough." >}}

Dino opens a new window and shows **Calling...** until your friend answers. When a small padlock appears at the top left, you are connected. Click it and Dino will confirm: "This call is encrypted with OMEMO", the same encryption that protects your messages.

{{< figure src="/images/posts/dino-tutorial/26-audio-call.png" alt="The window of an audio call in Dino with a padlock at the top left and three buttons at the bottom" caption="The buttons are for the microphone, for the camera and for ending the call." >}}

> **Can't your friend hear you?** Click the small arrow next to the microphone and choose the right one from the list. You choose the speakers in the same place.

A video call starts the same way. If the buttons disappear, move the mouse over the picture.

{{< clip src="/images/posts/dino-tutorial/27-video-call.mp4" poster="/images/posts/dino-tutorial/27-video-call.png" alt="A video call in Dino: Ivan chooses Video call, Dino shows Calling and then Georgi appears on the screen" caption="Ivan calls Georgi: 16 seconds, without sound. We cut out the wait for the answer." >}}

This is what your friend sees on their phone:

{{< shots >}}
{{< shot src="/images/posts/dino-tutorial/28-phone-ringing.png" alt="Conversations on Android shows an incoming video call from Ivan with the buttons Dismiss and Answer" caption="To pick up, Georgi taps Answer" >}}
{{< shot src="/images/posts/dino-tutorial/29-phone-video-call.png" alt="The video call in Conversations: Ivan in the middle and Georgi in the small picture" caption="The small picture is his own camera" >}}
{{< /shots >}}

Your friend needs an app that supports calls too, for example Conversations or Chatrix.One on Android, Monal on iPhone, or Dino. The phone icon appears in every one-to-one chat, so ask your friend first which app they use. If it is Gajim, your friend will not receive the call.

---

## Good to Know

- **Dino works only while its window is open.** If you close it, you will not receive messages or calls until you start it again. Minimise the window instead of closing it.
- **You decide what others see.** Open the menu with the three lines, choose **Preferences** and then **General**. There you can stop telling others that you are typing or that you have read a message.
- **You can use the same account on your phone.** For Android, install [Conversations](/en/posts/conversations-guide/), and for iPhone, [Monal](/en/posts/monal-turorial/). Older encrypted messages will stay only on your computer, and new ones will arrive on both devices.
- **Group chats work too.** Click **+**, then **Join Channel**, and type the address of the group.

---

*The screenshots were taken with Dino 0.5 from Flathub on Linux Mint. In December 2026 we compared the labels with the source code of version 0.5.1, and they are the same. The calls are between Dino 0.5 on Linux Mint 27 and Conversations 2.21.5 on Android, with test accounts and generated portraits instead of cameras. Questions? Write to us at admin@chatrix.one.*
