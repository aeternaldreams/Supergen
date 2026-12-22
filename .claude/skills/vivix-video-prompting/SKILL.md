---
name: vivix-video-prompting
description: Playbook for making AI video with the Vivix W1.2 API (api.vivix.ai) — choosing start-picture vs reference mode, prompts for fast action and shouted dialogue, keeping continuity across shots, reviewing takes, credit costs and render times, true 2K sharpness, and finishing for X. Use it whenever a project involves Vivix, W credits, native 2K or 1440p renders, retakes, or a multi-shot skit whose wreckage, props, faces or monsters must match from cut to cut, even if the user only says "render the next shot" or "redo that scene".
---

# Vivix W1.2 video prompting

Lessons from remaking a 40-second action-comedy skit in native 2K on
2026-12-22: 24 renders, 784 credits, 10 takes in the final cut. Lines marked
*(docs)* come from docs.vivix.ai; the rest was seen in our own renders, often
only once or twice, so treat it as a strong starting point, not a law.

For scenes made on supergen.video, use the `supergen-video-prompting` skill.

## 1. Before spending credits

- Check the balance and tell the user the cost before each batch.
  `scripts/vivix.py` prints the cost and sends nothing until you add `--go`.
- One try per shot. Retry only for a specific problem you can name and fix in
  the prompt. Most wasted takes came from sending a whole batch before seeing
  whether the first shots matched each other.
- Render in story order when continuity matters, because each finished shot is
  the reference for the next one (section 4).
- Log the time and credits of every render.
- Never ask for the API key in chat. In a cloud session the proxy can add it.

### Cost of plain `vivix-w1.2` *(docs, read 2026-12-22)*

| | 720p | 1080p | 1440p (2K) |
|---|---|---|---|
| Per second | 1.7 | 3.3 | 5 |

Reference pictures add 5 per job for up to five, then 5 for each extra one.
Voice samples add 1 per started 5 seconds of total audio, so trim a sample to
just under 5.0 s. Reference video at 2K adds 40 per second, which is rarely
worth it. The docs call these rates limited-time Black Friday prices, so check
them again. Auto, Fast and Ultra Fast cost more and only save time.

### Render times we measured (plain model, 2K)

| Job | Credits | Seconds |
|---|---|---|
| 5 s from a start picture | 25 | 61–87 |
| 5 s with 3 reference pictures | 30 | 65–89 |
| 5 s with pictures and 1 voice | 31 | 55–84 |
| 7 s, 3 pictures, 2 voices | 42 | 96 and 280 |
| 8 s from a start picture | 40 | 105 and 382 |
| 10 s, 5 pictures, 2 voices | 57 | 124 |

One 5 s reference job took 440 s while nine others sent with it took under
100 s. A slow
job is not a failed job: keep waiting, never send it twice.

## 2. Pick the mode

The two modes cannot be mixed in one job *(docs)*.

| | Start picture (`first_frame_image`) | References (`ref_images`, `ref_audios`) |
|---|---|---|
| Best for | A shot that must open on an exact picture | Dialogue with a voice sample, or matching another shot |
| Faces | Copied from the picture, flaws included | Kept well from one close-up per character |
| Voice sample | Not possible | Up to 4 files, 20 s in total |
| Fine detail | About twice as much in our takes | Softer, close to 1080p (section 6) |
| Watch out for | Extra-crisp first 16–40 frames | A tidy picture beats the text (section 4) |

Limits *(docs)*: 5–15 s per job, 8 pictures of 10 MB, one job per request, no
"continue this clip" option. A last frame can also be pinned, alone or with a
first frame.

House rules agreed with the user:

- Shots of **10 seconds or less**. Go to 15 only for calm scenes with little
  that can fail.
- **No reference videos.**
- **Always start from the user's high-resolution original picture**, never from
  a frame of an upscaled or compressed clip. Vivix copied a damaged eye from
  one such frame. If you don't have the original, ask for it.
- Vivix takes direct uploads, so pictures don't need to be hosted in a public
  repo.

## 3. Writing the prompt

### Structure that worked

1. **Roles:** say what each picture and audio file is for, and only that.
2. **Take:** length, "one continuous take in real time, no cuts".
3. **What is already true** in the first frame.
4. **Beats:** first / then / finally, with a deadline for each key beat.
5. **Locks:** who stands where, body rules, who speaks.
6. **Camera**, then **Sound**. End with "No music, no on-screen text", so the
   edit can add its own.

```
Image 1 defines <A>'s face and hair: <description>. Image 2 defines <B>'s face and clothes: <description>. Image 3 defines the place, the light and everything behind them, from the very first frame to the last: <what is destroyed, on fire, abandoned>. Audio 1 defines the timbre of <A>'s voice only. He is much louder here than in the sample: he is shouting.

One continuous <N>-second live-action take in real time, no cuts. <Energy in one sentence.>

<The danger> is already there when the take begins, as big and as close as in image 3. <What it keeps doing.>

First, right away, <action>, and before the first second is over <B> screams, <face>: "<line>" The instant <B> finishes, <A> barks back in one quick breath, <attitude>: "<line>" Then, by the <t>-second mark, <beat, with a new expression for each person>. Finally, <last picture>.

<B> speaks first, then <A>. Each says his one line exactly once, and the lips match the words. <A> stays on the left and <B> on the right. <Body rules.>

Camera: <framing, height, movement>. 35mm film look, crisp detail, <light>, natural skin texture.

Sound: <voices> loud, close and clear above <effects>. No music, no on-screen text.
```

For a start-picture job, drop the roles and begin with: "It starts exactly on
the first frame: <who and where>."

### Problems and the wording that fixed them

| Problem in the take | What fixed it |
|---|---|
| Frozen, uncanny face | Write a different expression for every beat. Never ask for an "unchanged expression". |
| Slow-motion feel | "In real time", "violently fast", "very rapid hammering hooves", and a time limit ("the whole jump lasts less than half a second"). |
| Jump hangs in the air | The start picture was already mid-jump. Begin the take before the jump and describe the obstacle in words. |
| Key action comes late | Put it first and give a deadline: "before the first second is over". Leave spare seconds to trim. |
| Calm, flat line reading | "Shouting over the chaos", "like a drill sergeant", "right on top of each other, with no pauses". This works even with a calm voice sample. |
| Question and answer don't connect | Film both in one take. |
| Accidental yawn or speech | "Mouth firmly shut, lips pressed together, jaw clenched." |
| Monsters too far away | "Already there when the take begins, a car's length away". "Getting closer" makes them start far off. |
| Gibberish in a scream | "They do not speak" helps but is no guarantee. Check a transcript and mute that part. |

### Half-human characters (centaur)

- **Separate horse head or ears:** say he has an ordinary human head, with
  human ears hidden under his hair, and that there is no separate horse. Avoid
  leaning over or slapping the horse's back. Frame him from the chest up when
  the action allows it.
- **Mane down a human back:** "From his neck to his waist he is an ordinary
  bare-skinned man, and his only hair is on his head", plus "only his head
  turns".

## 4. Continuity

This is where most retakes came from. Judge every take between its neighbours,
never alone.

- **Pass the finished chaos on.** Use a frame of the wrecked street as the only
  street picture. If a tidy picture of the same street is also attached, the
  street resets, whatever the text says.
- **Retaking a shot in the middle:** use a frame from the *start of the
  following kept shot* as the street reference. The retake then ends almost on
  that picture, and the cut nearly disappears. This was the best trick we
  found.
- **Don't chain shots from a last frame.** Sharpness jumped by about half at
  the join. One longer take, or references, looks better.
- **Follow every prop across the cut:** a car smashed in one shot must not be
  whole in the next. Often you can cut a few frames before the damage instead
  of paying for a retake.
- **Match the first frames.** Takes from a start picture begin extra crisp.
  Trim about 5–12 frames and slightly soften the rest until the picture
  settles, so the shot doesn't pop. `scripts/sharpness.py` shows where that is.
- **Match brightness and warmth** with a small colour gain. The numbers on the
  cut sheet show the gap.
- **Keep screen sides and eyelines** the same: name who is left and right, and
  have both people look back over the same shoulder at the same moment.

## 5. Review before showing the user

1. **Take:** look at frames across the whole clip, zoomed on faces, backs and
   hands.
2. **Words:** run speech-to-text on it. Check the exact line, its timing, and
   stray speech elsewhere.
3. **Sequence:** run `scripts/cutsheet.py` on the assembled cut and look at the
   last frame before and the first frame after every cut.
4. **Whole cut:** watch for dead time between an action and the next line.
5. **File:** check size, frame count and a clean decode, then sample frames for
   captions.

Claude can't hear audio. Say so, and leave the feel of the mix to the user.

Cheaper than a retake, in this order: trim or cut earlier, crop in (up to 1.6x
still looked good from 2K), speed up by 1.1–1.4x, mute a bad sound, paint out a
small fault using clean background from other frames of the same shot.

## 6. How sharp the 2K really is

The files are true 2560x1440, and compression is not the limit (mostly 15–30
Mbps). How much detail is inside them depends on the shot. We shrank frames to
1080p and back, and measured what was lost in the sharpest tenth of the
picture. A crisp 2K still, the user's own start picture, loses 4.6. A frame
that loses about 1 looks nearly the same at 1080p.

| Take | Made from | Movement | Lost at 1080p |
|---|---|---|---|
| Calm traffic, still camera | start picture | almost none | 3.8 and 4.3 |
| Calm street that turns to chaos | start picture | slow, then shaking | 1.8 and 2.6 |
| Gallop seen from behind | start picture | fast | 2.3 |
| Hilltop two-shot | references | slow | 2.3 |
| Close-up, blurred background | references | none | 1.6 |
| Shouted two-shot, jump, side gallop | references | mixed to fast | 1.0–1.1 |

What this means:

- **Calm, deep-focus shots get real 2K detail. Fast ones get about 1080p.** In
  one take the figure fell from 4.7 to 1.8 while the camera moved, and came
  back to 4.6 when it stopped.
- **Start-picture takes kept about twice as much detail as reference takes**
  (typically 2.4 against 1.3). The scenes differ, so this is a strong hint and
  not proof. When a shot needs no voice sample and sharpness matters, prefer a
  start picture.
- For a shot meant to show off the resolution, hold the camera still, keep the
  background in focus and let little move.
- 2K still pays off when you crop in or shrink to 1080p for a cleaner picture.
  Small faces in fast wide shots held up far better than in 576p clips that
  were upscaled afterwards.

**Not tested yet:** whether a 1080p Vivix render looks as good on X as a 2K
render shrunk to 1080p. If it does, it saves a third of the credits, mainly on
the fast shots.

`scripts/sharpness.py` repeats this measurement on any clip.

## 7. Finishing for X

- X's help pages give 1080p as the highest video resolution (read 2026-12-22).
  **Post the 1080p file made from the 2K master**, and keep the 2K file as the
  archive and for sites that support it.
- Edit without captions first, then burn them in last, at the final size of
  each version.
- Captions: Inter ExtraBold, white, thick black outline, bottom centre. Shouted
  lines in capitals. Sounds in small italic brackets, like [honking].
- 9:16: the 16:9 picture centred on a blurred copy of itself, title above,
  captions below.
- Mix to about -14.5 LUFS with peaks under -1.5 dB. Lower the music by about
  13 dB under spoken lines: louder music made the transcript mishear a word.
- Cut action to the music: put an impact on a downbeat.

## 8. Files, links and privacy

- Download every take at once and keep the originals. The docs give no expiry
  date for the links.
- API videos don't appear in Vivix's Studio history: API records are stored
  separately *(docs)*.
- A cloud session needs `api.vivix.ai`, `v.vivix.ai` and
  `clipgen-ap-east.vivix.ai` allowed. The last one serves the finished videos
  and isn't in the docs.
- Vivix uses uploads for training unless you opt out by email (their terms,
  read 2026-12-22). Tell the user before uploading a real person's picture or
  voice.

## 9. Scripts

Run them with Python 3. The last two need `opencv-python-headless` and `numpy`.

```bash
# upload a picture or voice sample, prints its link
python3 scripts/vivix.py <project-folder> up face.png

# start-picture job: shows the cost, sends only with --go
python3 scripts/vivix.py <project-folder> first <name> <picture-link> 8 1440p prompt.txt --go

# reference job: picture links, then voice links (or -) and their total seconds
python3 scripts/vivix.py <project-folder> ref <name> <link,link> <link,link|-> <audio-seconds> 7 1440p prompt.txt --go

# wait for all jobs, download them, log time and credits
python3 scripts/vivix.py <project-folder> wait

# last frame before and first frame after each cut (frame numbers of the cuts)
python3 scripts/cutsheet.py cut.mp4 sheet.jpg 147 186 224

# sharpness of the first frames, and real 2K detail at chosen frames
python3 scripts/sharpness.py take.mp4 20 60 100
```
