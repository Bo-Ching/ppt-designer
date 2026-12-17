# Research and architectural mapping
Prior research references: https://github.com/microsoft/presentations and https://github.com/aws-samples/generate-your-presentation-with-llm . These are public reference projects, not evidence of internal production architecture. This upgrade applies the previously discussed principles; upstream code was not copied or re-audited during this build.

Microsoft-inspired: versioned source plans and outputs, independent theme files, deterministic rendering and regression tests. AWS-inspired: schema-constrained intermediate data and separate rendering. The skill uses local JSON validation rather than Bedrock Tool Calling; no cloud dependency is introduced. Existing PptxGenJS renderer and reference assets are preserved. Visual QA is an additional skill-specific workflow.

## v0.3 selective MiniMax inspiration
Upstream: https://github.com/MiniMax-AI/skills/tree/main/skills/pptx-generator (repository MIT license). Adopt general ideas: reusable layout/visual components, per-slide work, preview and quality review. Do not import its implementation, assets, 18 palettes, arbitrary JS generation or unrestricted custom design. Preserve the existing enterprise style and validation pipeline. This comparison is an architectural design choice, not evidence that the vendors deploy this exact solution internally.
