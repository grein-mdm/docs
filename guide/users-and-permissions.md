# Users and permissions

Two settings decide what a person can do in a workspace: their **role** decides what they can change, and their **access level** decides which data they can see. The two are independent, so you can let a controller edit customer records without showing them bank details, or let an auditor see everything without changing anything. Admins manage both under **Settings**, which only admins see.

![Roles (Viewer, Editor, Admin) plotted against access levels (Public to Secret): an editor with Internal access never sees Sensitive annual revenue, and a viewer with Secret access sees every field but changes nothing.](../images/users-and-permissions-role-and-access-level.svg)

This page covers roles and users. For how access levels hide entity types and fields, see [Sensitivity labels](sensitivity.md).

## Roles

Every member of a workspace has one of three roles, and each role can do everything the one before it can. Your role is shown next to the workspace name in the top bar.

| | Viewer | Editor | Admin |
|---|:---:|:---:|:---:|
| Browse records, view [record history](viewing-and-editing.md#record-history), export CSV | ✓ | ✓ | ✓ |
| Look up entity types and fields in the [Data Dictionary](data-dictionary.md) | ✓ | ✓ | ✓ |
| Ask questions with [natural language query](ai-query.md), if the workspace has it | ✓ | ✓ | ✓ |
| Create, edit and delete records in Manual entry, one at a time or with [Bulk actions](viewing-and-editing.md#bulk-actions) | | ✓ | ✓ |
| [Import data](importing-data.md) by pasting it or uploading a file | | ✓ | ✓ |
| Review and fix records in [data stewardship](stewardship.md) (**Fix data issues**): combine duplicates, link references, correct values | | ✓ | ✓ |
| Create and change entity types and fields (**Schemas**), and set up how duplicates are found | | | ✓ |
| Manage [sources](sources.md) and their priority | | | ✓ |
| Set up [enrichments](validation-and-lookups.md#enrichments), [AI extraction](ai-extraction.md) included | | | ✓ |
| Trigger a [merge](merging.md) from the data grid | | | ✓ |
| Delete another source's values or whole records, [block deleted records](viewing-and-editing.md#blocking-deleted-records) from coming back and restore them, and [permanently delete](viewing-and-editing.md#permanently-deleting-a-record) a record | | | ✓ |
| Find a person's data and [remove it for good](personal-data.md) | | | ✓ |
| Manage users, sign-in methods and [API keys](api-keys.md) | | | ✓ |
| Change workspace settings: defaults and locale, the external AI model, billing, [audit exports](audit.md), purging history, [deleting the workspace](#deleting-a-workspace) | | | ✓ |

## Inviting a user

1. Go to **Settings** and click **Invite** in the **Users** section.
2. Fill in:
   - **Email**: the person's work email address. If they'll sign in with Microsoft, it must be the email of their Microsoft account. Grein ignores a `+` and what follows it before the `@`: `anna+grein@example.com` is `anna@example.com`.
   - **Display Name** (optional). Once they sign in with Microsoft, the name from their Microsoft account is used.
   - **Role**: Viewer, Editor or Admin. Defaults to Viewer.
   - **Access Level**: what data they can see (see [Sensitivity labels](sensitivity.md)). Defaults to Internal.
3. Click **Send invite**.

![The Invite User dialog: email, optional display name, role and access level.](../images/users-and-permissions-invite-user.png)

Grein emails the invitation, with your name, the workspace name and their role; it can take a minute or two to arrive. It has a button for each [sign-in method](#sign-in-methods) the workspace allows:

- **Open &lt;workspace&gt;** signs them in with Microsoft. They get access the next time they use **Sign in with Microsoft Entra** with that email address, through the link or not.
- **Set up a passkey** is for people without a Microsoft work or school account, or who'd rather not use it. Opening the link proves they own the address and lets them [create a passkey](#signing-in-with-a-passkey); they get access as soon as it's saved. The link works once. For someone who already has a passkey, the button is called **Use your passkey** and lets them sign in with that one.

Until then, the invitation is listed under **Pending invites** in the Users dialog, where you can **Revoke** it. An unused invitation expires after 30 days; invite the person again if they still need access. If they're already signed in to Grein, they don't need to sign in again: yours appears when they open the workspace list, or your workspace itself.

Invitations and revocations are recorded in the [privileged action log](audit.md#privileged-action-log) with the invited email address. If an invitation ends unused (revoked or expired) and the person neither signs in nor is invited again within 30 days, the address in the log is replaced by a pseudonym, **invitee #&lt;number&gt;**, and an entry with the action `invitee_anonymised` records it. The entries themselves stay. Once someone signs in, their address is handled like any other user's (see [what happens to a removed user's personal data](#what-happens-to-a-removed-users-personal-data)).

### Letting colleagues join automatically

Instead of inviting everyone, you can let people from your organisation join on their own. Sign in with Microsoft, then click **Set up** in the **Join automatically** section of the settings page, choose the **Role** (Viewer or Editor) and **Access Level** they get, and click **Turn on**.

From then on, anyone in your organisation's Microsoft Entra directory (the one you signed in with) who signs in to Grein with Microsoft for the first time joins the workspace straight away. The workspace's admins get an email each time. People who already have a Grein account still need an invitation, and nobody joins once the workspace has as many users as its plan allows. To stop it, click **Turn off**; people who already joined stay members.

### Plan limits on users

Your plan may limit the number of users in a workspace. Pending invitations count towards the limit. When it's reached, inviting someone else shows an error asking you to upgrade.

On the Free plan, a person can be in only one workspace. You can't invite someone who is already in another free workspace. If someone has invitations to several free workspaces, they join the one that invited them first and are told about the others when they sign in or open the workspace list. Those invitations stay open until they expire. They can open such a workspace once they have left their other free workspace, or once either workspace has moved to a paid plan.

## Signing in

There are two ways to sign in, and both lead to the same account: someone with a Microsoft account who also sets up a passkey can use either and sees the same workspaces.

- **Sign in with Microsoft Entra**, with a Microsoft work or school account.
- **Sign in with a passkey**, unlocked with a fingerprint, face, screen lock or security key. There's no password.

### Signing in with a passkey

You set up your first passkey from an emailed link: **Set up a passkey** in an [invitation](#inviting-a-user), a [passkey reset](#if-someone-loses-their-passkey) from an admin, or the email you get when you [sign up](#creating-a-workspace). If you don't have an account yet, Grein asks for your name. Click **Create passkey** and follow your browser's prompts. Depending on your device and browser, the passkey is saved on the device, in iCloud Keychain or Google Password Manager, or in a password manager such as 1Password. You're then signed in.

From then on, click **Sign in with a passkey** on the sign-in page and choose the passkey; you don't type your email address. Passkeys in iCloud Keychain, Google Password Manager or a password manager are available on all your devices. On a computer that doesn't have your passkey, choose the option to use a phone or other device in the browser's prompt, and scan the QR code with the phone that has it.

Passkeys need an up-to-date browser. If yours can't use them, the passkey buttons are disabled and a message says so.

### Managing your passkeys

Click your name at the top right and choose **Your account**. The page lists your passkeys (whether each is synced across devices or kept on one, and when it was last used) and the AI apps you've [connected to a workspace](mcp.md#connecting-as-yourself), which you can **Disconnect**. You can:

- **Add a passkey**, for example on a second device, so that losing one doesn't lock you out. This needs a sign-in within the last 10 minutes; otherwise, sign out and in again first. You can give it a name.
- **Rename** a passkey.
- **Delete** a passkey you no longer use. If passkeys are your only way in, you can't delete the last one. Deleting it in Grein doesn't remove it from your device; do that in your device's or password manager's settings.

People who sign in with Microsoft can add a passkey here too.

![The Your account page: your passkeys and the apps you connected.](../images/users-and-permissions-your-account.png)

### If someone loses their passkey

An admin can send them a new set-up link: in the Users dialog, click **Reset passkey** next to the user (**Send passkey link** if they have none yet) and confirm. The link goes to the user's own email address, works once and expires after 72 hours. When they set up a new passkey with it, their old passkeys stop working and they're signed out everywhere else, in case a lost device fell into the wrong hands. Until the link is used nothing changes, so a reset sent by mistake does no harm. You can send one at most every 10 minutes per user, and each is recorded in the [privileged action log](audit.md#privileged-action-log).

If a workspace's only admin loses their passkey, contact Grein support, who can send the link.

## Sign-in methods

By default, members can sign in either way. To limit that, click **Define** in the **Sign-in methods** section of the settings page, tick the methods you allow and click **Save sign-in methods**.

The methods differ when someone leaves your organisation. **Microsoft** sign-in follows your Microsoft Entra policies, such as multi-factor authentication and conditional access, and when IT disables someone's Microsoft account, they can no longer sign in to Grein. A **passkey** works on its own: when someone leaves, [remove them](#removing-a-user) from the workspace yourself. If your organisation manages everyone's access through Microsoft Entra, allow only Microsoft.

When a method is no longer allowed:

- Members signed in that way can't open the workspace. They see a page saying how it accepts sign-in, and can sign out and back in another way. Their workspace list marks it with the methods it accepts.
- New invitations offer only the allowed methods, and passkey set-up links already sent for the workspace stop working.
- **Reset passkey** isn't offered if passkeys aren't allowed.

You can't turn off the method you signed in with, so you can't lock yourself out. Changes are recorded in the [privileged action log](audit.md#privileged-action-log).

## Changing a user's role or access level

In the **Users** section of the settings page, click **Manage**. Choose a new value in the user's **Role** or **Access Level** dropdown; the change is saved at once. The **Sign-in** column shows how each user signs in: **Microsoft**, **Passkey**, or both.

![The Users dialog: each member's sign-in method, role and access level, with the pending invitations below.](../images/users-and-permissions-user-list.png)

A workspace always keeps at least one admin. You can't demote the only admin, or the [workspace owner](#the-workspace-owner): make another user an admin, or another admin the owner, first.

Role and access level changes are recorded in the [privileged action log](audit.md#privileged-action-log).

## Removing a user

Click **Remove** next to the user in the Users dialog and confirm. They lose access to the workspace, and the AI apps they connected to it are disconnected. Their changes stay in the record history and [audit trail](audit.md), attributed to them. You can't remove the last user, the only admin or the owner. Removals are recorded in the [privileged action log](audit.md#privileged-action-log).

### What happens to a removed user's personal data

When someone has been removed from every Grein workspace they belonged to and hasn't signed in for 30 days, their account is anonymised. If they're added back to a workspace within those 30 days, nothing changes. Anonymising:

- removes their name, email address, Microsoft sign-in identity and passkeys from Grein, and disconnects their AI apps
- shows them as **Former user #&lt;number&gt;** in record history
- replaces their email address in the privileged action log with the same **Former user #&lt;number&gt;** and removes the IP addresses of their actions. The entries stay, so the log still shows what happened and which actions one person took. An entry with the action `user_anonymised` records it.

If the person signs in again later, they start with a new, empty account. A person can also ask to be anonymised at once: remove them from your workspace, then contact Grein support.

> [!TIP]
> To keep a record of who a former user was, for example for an investigation, [export the privileged action log](audit.md#exporting-audit-data) before the account is anonymised.

## The workspace owner

Every workspace has an owner: an admin who is Grein's contact for legal matters, such as accepting the terms. Being the owner gives no extra rights. Any admin can hand the role over with **Make owner** next to another admin in the Users dialog; both are emailed.

## Multiple workspaces

One account can belong to several workspaces, with a separate role and access level in each. Being an admin in one gives no rights in another. Switch workspaces from the workspace name in the top bar.

## Creating a workspace

To start, go to [app.grein.se/start](https://app.grein.se/start), or click **Start for free** or a plan's **Start with** button on the Grein website. New to Grein? Either:

- enter your work email address and click **Email me a link**. Open the link in the email (it works for 24 hours) and [create a passkey](#signing-in-with-a-passkey); or
- click **Sign up with Microsoft Entra**, with your Microsoft work or school account.

Addresses at free or temporary email services (such as Gmail, Outlook.com or Proton Mail) can't be used to sign up by email. If the address already has a Grein account, the email says so instead of carrying a link: sign in as usual. If you already use Grein, sign in to add another workspace.

When you don't belong to any workspace yet, Grein then asks you to create one; otherwise, choose **Create new workspace** in the workspace list. Give it a name and the details of the organisation it belongs to. You become its admin and [owner](#the-workspace-owner), with the **Secret** access level so you see all its data; you can lower it later in the Users dialog. A workspace that Grein sets up for you works the same way: its first admin gets Secret too.

### Choosing a plan

Choose the workspace's **Plan**. The website's buttons choose it for you, and you can change it here. For a paid plan, also choose monthly or annual **Billing**. The workspace is created on the Free plan, and you then go straight to the payment page. If you leave the payment page, the workspace stays on Free, and you can upgrade later under **Settings** → **Billing**.

If you're already in a workspace on the Free plan, you can't create another one: upgrade the one you're in, or ask its admin to remove you. A promo code for another plan still works.

### Promo codes

A promo code puts a workspace on the plan it was made for, at no charge. A code may be limited to a number of workspaces or have an expiry date; if it's no longer valid, you'll see a message, and you can try again or leave it out. After 10 wrong codes, wait 15 minutes before trying another.

- **For a new workspace:** enter the code in **Promo code (optional)** when you create it. A link you were given with the code fills it in for you. A valid code decides the plan, whichever plan is selected.
- **For a workspace you have:** an admin enters it under **Settings** → **Billing** → **Have a promo code?**. This isn't possible while the workspace has a subscription: [cancel the subscription](#cancelling-a-subscription) first, and enter the code once it has ended.

The workspace keeps the code's plan. If it later subscribes and cancels, or is deleted and restored, it moves to the Free plan like any other.

### Cancelling a subscription

An admin cancels the subscription under **Settings** → **Billing** → **Cancel subscription**. The workspace keeps its plan until the end of the period you have paid for, and then moves to the Free plan; nothing is deleted. Until then, **Keep subscription** in the same place undoes the cancellation.

## Deleting a workspace

An admin can delete the workspace with **Delete workspace…** in the **Danger Zone** section of the settings page.

- Everyone loses access at once, API keys and the OData feed included, and the workspace disappears from everyone's workspace list.
- The subscription, if any, is cancelled at once, and the workspace moves to the Free plan.
- Every admin gets an email saying who deleted it and when it will be permanently deleted.

> [!WARNING]
> Seven days later, the workspace and all its data are permanently deleted. This can't be undone. If you deleted it by mistake, reply to the email before then: the workspace is restored with all its data, on the Free plan. Subscribe again under **Settings** to get your plan back.

## Inactive workspaces

A workspace that nobody uses for a long time is deleted. Any of these counts as use:

- anyone in the workspace, with any role, opening it in Grein
- a request with one of its API keys to the [REST API](api.md) or the [OData feed](odata.md)

Refused requests, for example with a disabled key, don't count.

When a workspace hasn't been used for that long, every admin gets an email saying when it was last used. To keep it, open it (the email has a link) or make a request with one of its API keys within **7 days**; that cancels the warning, and the clock starts over. If nobody does, the workspace is deleted just as [when an admin deletes it](#deleting-a-workspace): access ends at once, the admins get another email, and everything is permanently deleted 7 days later unless you reply to that email first.

Workspaces with an active subscription are never deleted for inactivity.

## Workspace maintenance

Grein's platform administrator can put a workspace under maintenance for a short time, for example to restore its data. Meanwhile nobody can open it, its own admins included: they see an **Under maintenance** page, sometimes with a note on when it's expected back, and the workspace list marks it **Under maintenance**. API keys and the OData feed are refused too (see [REST API](api.md#maintenance)).

If you were working in the workspace when maintenance started, your next click shows the maintenance page. Anything you'd saved is kept. Once maintenance ends, click **Try again** or open the workspace as usual.

---

[← Back to overview](../README.md)
