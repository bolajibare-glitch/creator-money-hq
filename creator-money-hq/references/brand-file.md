# The brand file

Save it as `brand.json`. Only `colors.primary` is required. File paths are read from the folder the brand file is in.

```json
{
  "title": "Money HQ",
  "name": "Amara",
  "business": "Amara Creates",
  "base_currency": "GHS",
  "currencies": ["USD", "GBP"],
  "rates": {"USD": 11.2, "GBP": 14.9},
  "show": "GHS",
  "shops": ["Gumroad", "Stan Store"],
  "tax_percent": 0,
  "logo": "logo.png",
  "colors": {"primary": "#ff6b4a", "secondary": "#1f5c57", "accent": "#ffc83d"},
  "fonts": {"heading": "Outfit", "body": "DM Sans"}
}
```

| Setting | What it does |
|---|---|
| `title` | Name of the page. "Money HQ" if left out. |
| `name` | First name, used in "Hello, Amara". |
| `business` | Shown on invoices when there is no logo. |
| `base_currency` | Main currency. Everything is added up in this one. |
| `currencies` | Other currencies they get paid in. Leave out if there is only one; the currency switch then disappears. |
| `rates` | For each other currency, how much of the **main** currency one unit is worth. Main currency cedis: `"USD": 11.2`. Main currency pounds, other naira: `"NGN": 0.0005`. The page always shows it the natural way round. |
| `show` | Currency to show first. The main one if left out. |
| `usd_in_base` | Only for the preview, when dollars are not in `currencies`: roughly how much one dollar is in the main currency, so the made-up numbers look real. |
| `custom_currencies` | For one the script does not know: `{"ETB": {"symbol": "Br", "name": "Birr", "decimals": 2}}`. |
| `tax_percent` | Percent to set aside, shown on the Year page. |
| `logo` | PNG, JPG, WebP or SVG. |

## Colours

- `primary`: the main brand colour. Leads the menu and buttons.
- `secondary`, `accent`: used in charts, highlights and labels. Worked out from the primary if left out.
- `dark`: colour for words. Worked out if left out. It must be very dark.
- `light`: page background for the Bold look. It must be very pale.

With more than three brand colours, use the strongest three and name the ones you left out.

## Fonts

- `heading`, `body`: any Google Fonts name, spelled as Google Fonts spells it. With only one brand font, use it for `heading` and the body gets a plain partner.
- `heading_weight`: 100 to 900. The default is 800. Use 400 for display fonts that come in one weight, such as Anton or Abril Fatface.
- `files`: for a brand font that is not on Google Fonts, if they send the font file:
  `[{"family": "Brand Sans", "src": "BrandSans.woff2", "weight": "400 800"}]`, then use the same family name in `heading` or `body`. The file goes inside their page, so ask if their licence allows web use.
- With no file, pick the closest Google font and tell them which one you used.

Leave `fonts` out to give each look its own pair.

## Changing one look

```json
"looks": {"soft": {"name": "Sunday", "note": "Round and calm", "vars": {"btn": "#1f5c57", "btn-fg": "#ffffff"}}}
```

Useful `vars`: `bg` page, `card` cards, `ink` words, `nav` and `nav-fg` menu and its words, `on` and `on-fg` the open page in the menu, `btn` and `btn-fg` main buttons, `keep` and `keep-fg` the highlighted card, `accent-soft` notes and labels, `c1` to `c4` chart colours, `r` corner size. Change a background and the words on it together. The script checks them again.
