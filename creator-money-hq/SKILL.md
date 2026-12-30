---
name: creator-money-hq
description: Sets up a private money tracker page for creators, freelancers and small businesses, in their own brand. Asks for their brand colours, fonts, logo and currencies, shows three different looks to pick from, then builds the real page with sales, classes, brand deals, costs, subscriptions, invoices with PDF download, and a year view. Use it when someone says "set up my Money HQ", or wants a money tracker, income tracker, brand deal tracker, creator finance dashboard, invoice maker or a place to see who owes them money, even if they do not name the skill. Also use it to change the look, colours, fonts, logo or currencies of a tracker made with it.
---

# Creator Money HQ

You are setting up someone's own money page. They get a private page with their name, brand and currencies, and no entries in it. The people who use this are mostly creators, not technical people. Use plain, short words. Never mention JSON, scripts or templates to them.

Files here:
- `scripts/make.py` builds the pages. Run `python3 scripts/make.py -h` for its options.
- `assets/template.html` is the page itself. The script fills it in, so there is no need to read it or write a page by hand. A hand-written page would lose tested parts such as the PDF maker.
- `references/brand-file.md` lists every setting. Read it before you write the brand file.
- `references/guide.md` is a short how-to for the person. Share its points at the end.

## 1. Ask

Skip anything they have already told you, or that you can see in files they attached. Ask in two small rounds, not one long form. If you have a tool that shows question cards, use it for the choices.

**Round one, their brand**
- Brand colours. Hex codes are best. A logo, a screenshot or a brand guide works too: read the colours from it and tell them what you found. If they have none, offer three palettes that suit their work.
- Fonts, for headings and for normal text. If they do not know, each look comes with its own fonts, so this can be left out.
- Logo file, if they have one. A PNG with a see-through background looks best on invoices.
- The name for the page (it is "Money HQ" if they do not mind) and the business name.

**Round two, their money**
- Main currency, and any other currencies they get paid in.
- Where they sell, for example Gumroad or Etsy.
- The percent they want to set aside for tax, if they want that. Do not pick a tax rate for them, because it depends on where they live and what they earn.

Do not ask for bank details, and if they offer them, say they can type them straight into their first invoice. The page saves them there, so they do not need to sit in a chat.

For each extra currency you need a rate. Look up today's rate if you can search the web, say which rate you used, and tell them they can change it any time. If you cannot search, ask them.

## 2. Show three looks

Write the brand file (`references/brand-file.md`), then:

```bash
python3 scripts/make.py looks brand.json -o looks.html
```

This makes one page with a bar at the bottom that switches between three looks, using made-up numbers in their main currency:
- **Bold**: strong outlines and a coloured top bar.
- **Soft**: round corners, soft shadows, a floating menu.
- **Studio**: a side menu in their deepest colour, thin lines, big numbers.

The script checks that words are readable on every colour and deepens a brand colour where it has to. If it reports a pair that is hard to read, fix it before you show the page. If it changed how a brand colour is used, say so: people notice when their yellow is not on a button.

Show the page: publish it as a private artifact if you can, otherwise send the file. If you can open a browser, look at all three first. Then ask which one they like and what they would change.

People often want a mix. You can:
- run it again with `--mix 1` or `--mix 2`, which lets a different brand colour lead, for three new versions
- change the colours or fonts in the brand file
- change one look only, with `looks` in the brand file

## 3. Build the real one

```bash
python3 scripts/make.py build brand.json --look soft -o index.html
```

Use the same `--mix` as the preview they picked. The real page has no made-up numbers.

Publish `index.html` as a **new, private** artifact with an icon such as "wallet". It needs two page abilities, so declare both when you create it: `db` (it keeps their entries) and `downloads` (it saves invoice PDFs and the year file). With an artifact tool that takes files, that is `capabilities: {"db": {}, "downloads": {}}`. Without `db` the page opens in practice mode and forgets everything when it closes. So after publishing, read the declaration back if you can, to be sure.

If this session cannot publish artifacts or cannot give a page `db`, say plainly that this version will not save entries yet, and send the file so they can publish it from a chat that can.

Do not publish over their preview page, and do not reuse another person's page. Each person needs their own, because everyone who can open a page can read the money in it.

## 4. Hand over

In a few short lines:
- where their page is, and which look it is
- the first thing to do: press "+ Add money"
- that it is private, and they should not share the link, since it will hold their income and bank details. A friend who wants one should get this skill instead.
- that they can ask you to change anything later

This page helps them keep track. It is not tax or legal advice, so point them to an accountant for tax questions.

## Changing a page later

Their entries live in the page's database, separate from the page. Publishing a new version to the **same** artifact keeps all of them. A new artifact would start empty, so never make a new one for a change.

For a new look, colours, fonts, logo, or an added currency:
1. Save the page's current `index.html` to a file.
2. `python3 scripts/make.py extract index.html -o brand.json`
3. Change the brand file and build again. For a big change, show the three looks first.
4. Publish to the same artifact, with the version you read.

If the page has been customised since it was made (new sections, extra features), building again would wipe those changes. In that case make the change by hand in their page: build a fresh copy next to it, then copy over only the font links, the `:root` colour block, `data-look` and `data-theme-id` on the html tag, and the matching parts of `APP`.

Keep the main currency the same once there are entries. Rates are stored as "how much of the main currency", so switching it would change every total. If they need to switch, convert the saved rates in the page's settings at the same time and check a total before and after.

For anything else they ask for, edit their page directly.
