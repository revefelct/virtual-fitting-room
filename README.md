# Virtual fitting room

A shared closet for two. Photograph your clothes, ask what to wear, and see complete looks side by side, his and hers.

**What it does**

- **Logs clothes** from a photo, a tag or a barcode. Colors are measured from the pixels and can be corrected for the light in the room.
- **Styles from what you own**: an event, what goes with a piece, his and hers, or "do I own this?"
- **Checks every outfit** with fixed rules (`public/engine.js`): complete outfit, dress level, near-miss colors (CIEDE2000), clashing patterns, pieces in the wash.
- **Never fakes a picture**: a piece without a photo shows a plain placeholder with its measured color. Add the photo whenever you like; details you typed or checked stay as they are.
- **Shows looks as boards**: frames laid out head to toe at one shared height, so two outfits read together on a phone, a folding phone or a desktop.
- **On you** (optional): `public/fit.js` lays your real garment photos over your own full-length photo, matched at shoulders, waist, hips, knees and ankles. It is a preview of the outfit, not of the exact fit.

## Run it on Netlify

[![Deploy to Netlify](https://www.netlify.com/img/deploy/button.svg)](https://app.netlify.com/start/deploy?repository=https://github.com/revefelct/virtual-fitting-room)

Without any settings the site is a public demo with a sample closet. To open your own closet and live styling, add these under **Project configuration > Environment variables**, then redeploy:

| Variable | Needed | What it is |
|---|---|---|
| `FITTING_ROOM_CODE` | Yes | The household code, at least 8 characters. Anyone who has it sees and edits the closet. |
| `AI_MONTHLY_BUDGET_USD` | No | Hard stop for AI spending each month. Default `0.75`. |
| `AI_MODEL`, `AI_PRICE_PER_M` | No | Claude model, and its price per million tokens as `input,output`. Default `claude-sonnet-5-5` and `3,15`. |
| `ANTHROPIC_API_KEY` | No | Your own key. Without one, Netlify's AI Gateway is used and draws on your Netlify credits. |

## Privacy

Closet data and garment photos are stored in Netlify Blobs behind the household code. A photo of a person is kept only in that person's browser. It is sent to Claude once to find the body's outline and the server deletes its copy after the answer. Photos of anyone who may be under 18 are refused.

## Layout

- `public/` the site: plain HTML, CSS and JavaScript, no build step
- `netlify/functions/` storage, sign-in and the background call to Claude
- `test/` color math, outfit rules, access and budget tests: `npm install && npm test`

Fonts: Bodoni Moda and Instrument Sans, both under the SIL Open Font License.
