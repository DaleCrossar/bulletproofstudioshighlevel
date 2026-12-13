# Vendored copy

- Source: https://github.com/Tejashmakwana/motionmaxxing (Tejas Makwana, Apache-2.0; see LICENSE and NOTICE,
  including the bundled third-party licences: GSAP Standard "No Charge" licence, three.js MIT, opentype.js MIT, Inter OFL).
- Commit: 8c8ec0f2a6f6c9a0da15cd24f7b1298ab298368c, copied 2026-12-13, unmodified (cp; rsync not available).
- Left out: docs/media/ (README demo GIFs/MP4s with third-party showcase brands, ~20 MB).
- Found via @artem.novitckii's Instagram reel Dgw_REyM9Op (10 Dec 2026), which names motionmaxxing as one of
  five motion repos. The other four are gated behind a "comment MOTION" offer and are not included.
- To update: re-clone, review the scripts (network: the target brand site, api.svgl.app, cdn.jsdelivr.net
  simple-icons, and api.elevenlabs.io only with a key), then replace this folder.
- Verified 2026-12-13 in the cloud container: providers.sh ready (Chrome, ffmpeg 6.1, Node 22, Python 3.13);
  no HyperFrames, ElevenLabs or Codex image gen, so it renders plain HTML/GSAP with no VO or music. examples/selftest rendered
  240/240 frames; look.py gates G0 and G2 PASS, G3 FAIL on the sample itself (final shot 29% > 25%); lint.mjs G5 PASS.
