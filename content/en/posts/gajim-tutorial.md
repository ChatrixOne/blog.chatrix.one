---
title: "Gajim on Linux: Encrypted Chat Without a Phone Number"
date: 2026-05-26
lastmod: 2026-12-24
description: "Install the Gajim chat app on Linux, create a free XMPP account on Chatrix.One and turn on encryption for every chat. A step-by-step guide with screenshots, no terminal needed."
tags: ["linux", "xmpp", "gajim", "privacy", "chat", "tutorial"]
image: "/images/posts/gajim-tutorial/card.jpg"
---

Georgi installed Linux Mint on an old laptop, and it is fast again. The only thing missing is an app for chatting with friends even when the phone is out of reach, without giving away a phone number.

Gajim is a free, open-source chat app that works with XMPP (Jabber). All it needs is an address that looks like an email. In this guide we will install Gajim, create an account on Chatrix.One, a free Bulgarian XMPP server, turn on encryption and send the first message. You will not need a terminal.

It takes about ten minutes.

---

## Step 1 - Install Gajim

Open the app store of your distribution. On Linux Mint it is called **Software Manager**. Search for **gajim**, open its page and click **Install**.

{{< figure src="/images/posts/gajim-tutorial/02-install-and-launch.png" alt="The Gajim page in Software Manager with Flatpak (Flathub) selected and a Launch button" caption="The list under the buttons sets where the app comes from. Choose <strong>Flatpak (Flathub)</strong>." >}}

When you see the **Launch** button, Gajim is installed. Click it.

> **Why Flathub?** It has the newest version, while some distributions offer an older one with different screens. If your app store does not have Flathub, see [how to add it](https://flathub.org/setup).

---

## Step 2 - Create an Account

The first time you start Gajim, it opens the **Add Account** window. If you already have an XMPP account, go straight to Step 3.

1. Click **Sign Up**.
2. Type `chatrix.one` and click **Sign Up** again.
3. Click **Visit Website**. The registration continues in your browser.

{{< figure src="/images/posts/gajim-tutorial/04-choose-server.png" alt="The Sign Up window in Gajim with a field for choosing a server" caption="You can choose any server that accepts new accounts. You will reach your friends either way." >}}

On the website, tick **I am human** and click **Continue**. By doing this you agree to the [Chatrix.One rules](https://docs.chatrix.one/en/terms/), so read them first. Then click **Select** under **Gajim**.

> **Using a VPN or Tor?** Turn it off while you create the account. The rules do not allow registration from such addresses, because almost all spam bots come from there, and your account may be suspended.

Finally, choose a username and a password, and click **Submit**.

{{< figure src="/images/posts/gajim-tutorial/08-registration-form.png" alt="The Chatrix.One registration form with the username gajim and a hidden password" caption="The username becomes part of your address, for example <strong>georgi@chatrix.one</strong>." >}}

> **Keep your password in a safe place** before you close the page. You did not give an email or a phone number, so the password is the only proof that the account is yours. If you forget it, you will have to create a new account.

---

## Step 3 - Log In

Go back to Gajim and click **Back** until you see the **Welcome** screen again. Type your full address and your password, then click **Log In**.

{{< figure src="/images/posts/gajim-tutorial/12-enter-password.png" alt="The Add Account window in Gajim with the address gajim@chatrix.one and a hidden password" caption="Type the whole address, including @chatrix.one." >}}

When you see **Account has been added successfully**, click **Connect**.

---

## Step 4 - Answer the Welcome Bot

This step is only for new Chatrix.One accounts. In the chat list, look for the message from `welcome@chatrix.one`.

{{< welcome-bot >}}Encryption is still off in Gajim, so you can simply reply. We will turn it on in the next step.{{< /welcome-bot >}}

{{< figure src="/images/posts/gajim-tutorial/14-welcome-message.png" alt="The main Gajim window with a message with useful links from chatrix.one and an open lock at the bottom right" caption="The open lock is at the bottom right. This message is from the server itself and needs no answer." >}}

---

## Step 5 - Turn On Encryption for Every Chat

Do not skip this step. Gajim supports end-to-end encryption with OMEMO, the same kind Conversations uses, but a new installation does not turn it on for you.

1. Click the **gear** at the bottom left.
2. Under **Accounts**, click your account.
3. Open **Privacy**.
4. Set **Default Encryption** to **OMEMO**.

{{< figure src="/images/posts/gajim-tutorial/15-general-settings.png" alt="The Gajim preferences with the Accounts section and the account Gajim at the bottom of the list on the left" caption="Your account is at the bottom of the list on the left, below the general settings." >}}

> **Important:** without this setting, your messages are sent unencrypted and the server can read them.

If you want to know what OMEMO protects and what it does not, read [XMPP encryption explained](/en/posts/xmpp-encryption-explained/).

---

## Step 6 - Add a Friend and Send Your First Message

Click the blue **+** button above the chat list and choose **Add Contact**. Type your friend's address and click **Next**.

{{< figure src="/images/posts/gajim-tutorial/18-add-contact.png" alt="The Add Contact window in Gajim with the address dino@chatrix.one" caption="Your friend can be on any XMPP server, not only on Chatrix.One." >}}

On the next screen you can change the short greeting. Click **Add Contact** and your friend will receive the request.

Before you write your first message, look at the lock to the right of the message field. It should be closed. If it is open, click it and choose **OMEMO**.

{{< figure src="/images/posts/gajim-tutorial/21-chat-window.png" alt="A chat in Gajim with a photo, emoji and a green shield next to the encrypted messages" caption="The green shield next to a message means that it is encrypted." >}}

---

## Good to Know

- **Gajim keeps running after you close the window.** When you close it, choose **Hide (Tray Icon)** to keep receiving messages. If you do not see an icon near the clock, start Gajim again from the menu and the window will come back.
- **You can use the same account on your phone.** For Android, install [Conversations](/en/posts/conversations-guide/), and for iPhone, [Monal](/en/posts/monal-turorial/). Older encrypted messages will stay only on your computer, and new ones will arrive on both devices.
- **There are no voice or video calls.** Gajim removed them in version 2.0. To make calls from a Linux computer, try [Dino](/en/posts/dino-tutorial/).
- **There is a Windows version too.** Get it from [gajim.org](https://gajim.org/download/). The steps after the installation are the same.

---

*The screenshots were taken with Gajim 2.4.6 from Flathub on Linux Mint. In December 2026 we compared the labels with the source code of version 2.8.0, and they are the same. Questions? Write to us at admin@chatrix.one.*
