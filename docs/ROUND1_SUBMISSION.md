# Round 1 · copy for Reskilll

**Team** outlier · **Lead** Gaurav Singh, IIT (BHU) Varanasi · **Track** Open Innovation

## Project name

AccessProof - Offline AI for Repeatable Access Inspections

## Idea

AccessProof helps campus facilities teams and accessibility volunteers repeat inspections of entrances, ramp approaches and short passages. A chair can appear after yesterday’s visit. If today’s photograph omits half the approach, a reviewer may be unable to tell what changed.

Each checkpoint stores a reference view and an operator-drawn inspection area. On a return visit, the Android phone guides alignment, checks motion and image quality, and runs a compact vision model locally. It groups repeated chair and bicycle candidates within a scan. Poor observations prompt a specific retake. Both detections and empty results require human review. Operators can correct findings, add unsupported observations manually and compare timestamped evidence with the reference.

The core workflow is designed for offline use with the phone’s camera, motion sensing, on-device inference and local storage. Optional synchronisation lets a team review selected records.

Our contribution is to combine guided repeat capture, temporal grouping and explicit evidence-quality states, then test whether that combination helps reviewers. We propose 80 clips across eight checkpoints to compare usable evidence, duplicate findings, review time and phone resource use against simpler workflows. We have no field accuracy or handset performance results yet.

AccessProof assists human inspection. It does not certify accessibility, measure physical clearance or provide autonomous navigation.

## Public idea link

https://github.com/GauravSRC/accessproof

## Optional live link

https://accessproof-dun.vercel.app

This anonymous presentation includes a synthetic walkthrough and downloadable proposal. The separate [team review](https://accessproof-dun.vercel.app/review) requires a pilot login. Use the homepage for judges and keep pilot credentials private. The Android application runs the detector. Submit by **15 December 2026, 23:59 IST** via [Reskilll](https://iqoobuilderscup.reskilll.com/). The team submits the form.
