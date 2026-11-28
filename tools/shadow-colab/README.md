# Shadow on Colab

## What Shadow is

Shadow is a separate helper AI for Jarvis.
Your Chromebook is too small to run an AI model (it has 2.7 GB of RAM).
So the model runs on a free Google computer with a GPU instead.
Your home server talks to it over a private link that needs a secret token.

## What it costs

Nothing.

- Google Colab free tier gives you the GPU.
- A Cloudflare "quick tunnel" gives you the link. It needs no account.
- The only account you need is your Google account.

## Set it up

1. On the Chromebook, open the **Files** app.
2. Go to **Linux files → ai-village → tools → shadow-colab**. The file you need is `shadow_colab.ipynb`.
3. In Chrome, open **colab.research.google.com** and sign in with Google.
4. Click **File → Upload notebook**.
5. Click **Browse**. Pick **Linux files** on the left, then **ai-village → tools → shadow-colab → shadow_colab.ipynb**.
6. Optional, but handy: keep the same token every time.
   1. Click the **key icon** in the left bar of Colab ("Secrets").
   2. Click **Add new secret**.
   3. Name: `SHADOW_TOKEN`
   4. Value: a long random password, at least 20 characters. Longer is better.
   5. Turn on **Notebook access**.
7. Click **Runtime → Change runtime type**. Pick **T4 GPU**. Click **Save**.
8. Click **Runtime → Run all**. If Colab asks about access to the secret, click **Grant access**.
9. Wait about 5 to 10 minutes the first time. The model is about 5 GB.
10. A big box appears with two lines:
    - `Shadow URL  : https://something.trycloudflare.com/v1`
    - `Shadow token: ...`
11. Open **Jarvis → ⚙️ Settings**.
12. Paste the URL into **"Colab / Venice Shadow URL"**.
13. Paste the token into **"Shadow token"**.
14. Click **Save**.
15. Test it. Say: **"Jarvis, ask Shadow to list its files"**.

Leave the Colab tab open while you use Shadow. The last running cell prints a heartbeat every 5 minutes. That is normal.

## When you are done

1. Press the stop button on the heartbeat cell.
2. Run the last cell, **"Stop Shadow"**.

Or just click **Runtime → Disconnect and delete runtime**.

## Next time

1. Open the notebook in Colab again.
2. Click **Runtime → Run all**.
3. The URL is **new every time**. Paste the new URL into Jarvis Settings and Save.
4. The token is also new, unless you saved the `SHADOW_TOKEN` secret in step 6.

## Free Colab limits

- Colab disconnects after about 90 minutes if the tab is idle.
- Every session ends after about 12 hours. Sometimes sooner when GPUs are busy.
- Sometimes no free GPU is available. Try again later.
- When a session ends, do the "Next time" steps.

## Safety

- The tunnel URL is public. It is useless without the token. Every request without the right token is refused.
- **Never share the token.** Do not post a screenshot of the box. If it leaks, stop the notebook and run it again with a new token.
- The token is kept in memory only. The notebook never saves it to Google Drive or to disk.
- Only chat and "list models" are allowed through the link. Nobody can download or delete models through it.
- The link refuses requests over 2 MB and more than 30 requests per minute.
- The notebook's log shows only method, path, status and time. It never shows your prompts or the token.
- On your side, Shadow's Python runs inside a **bubblewrap sandbox**. It can see only `workspaces/shadow`. It has no network, no keys and no town data.
- Shadow's replies stay in the Shadow panel. They never go to Gemini or Claude, to `town.db`, or to your notes.
- What you send to Shadow is processed on Google's Colab computer and passes through Cloudflare. Do not send passwords or keys.
- Colab's free tier terms forbid some uses. Keep it to normal work.

## Troubleshooting

**"NO GPU FOUND"**
Click **Runtime → Change runtime type → T4 GPU → Save**. Then **Runtime → Run all**.
If T4 GPU is greyed out, the free GPUs are busy. Try again in an hour.

**The URL box is not printed**
Run the tunnel cell (step 6 in the notebook) again. Cloudflare is sometimes busy.
If it still fails, click **Runtime → Run all**.

**Jarvis says 401 or "unauthorized"**
The token in Jarvis does not match. Copy the token from the box again. Check for a missing letter or an extra space. Save.
Remember: without the `SHADOW_TOKEN` secret, the token changes every run.

**Jarvis says 404**
Check the URL ends in `/v1`. Copy it again from the box.

**The first reply is slow**
That is normal. The model has to load onto the GPU. It can take up to a minute. Later replies are faster.
A single reply that takes longer than about 100 seconds is cut off by Cloudflare. Ask a shorter question.

**Jarvis says 429**
Too many requests in one minute. Wait a minute and try again.

**"Session ended", or Shadow stopped answering**
Colab closed the session. Open the notebook, click **Runtime → Run all**, and paste the new URL (and token) into Jarvis Settings.

**The model download fails**
Check the `MODEL` line in the Settings cell. The default is `qwen2.5:7b-instruct`. Then run all again.
