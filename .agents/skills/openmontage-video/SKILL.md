---
name: openmontage-video
description: Use OpenMontage in the Editor project to plan, edit, caption, render, or review videos, including turning existing footage into vertical social clips and planning motion graphics. Use when the user explicitly requests OpenMontage or an OpenMontage production capability.
---

# OpenMontage for Editor

Resolve the Editor root from this skill's directory (`../../..`), then use its
`OpenMontage` subdirectory as the working directory for OpenMontage commands.
Resolve the user's source files from the Editor workspace before changing
directories. Use a new output path under Editor's `output/` for local edits.

- For direct local cuts, resizing, concatenation, or audio extraction, read
  `OpenMontage/.agents/skills/video-edit/SKILL.md` from the Editor root. Use
  FFmpeg and check the finished file with FFprobe.
- For production pipelines, open `OpenMontage/AGENT_GUIDE.md` and
  `OpenMontage/PROJECT_CONTEXT.md`. Select the pipeline for the requested output.
  For footage-led work, locate the source-media review stage before making
  changes. Read the selected stage and provider guides as needed.
- Check that the selected tools and dependencies are available before rendering.
  For workflows that require remote providers, identify the provider, required
  configuration, and estimated cost before submitting media or starting a paid job.

When the user requests Editor's existing rough-cut workflow, use
`.claude/skills/rough-cut/SKILL.md` from the Editor root.
