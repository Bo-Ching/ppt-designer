# Changelog
## 0.3.0
- Two original theme files and reference decks preserved unchanged.
- Added eight approved reusable components and single-slide renderer module.
- Closed JSON schema, semantic grid/placement/data/style validation, per-slide mode restrictions.
- Strict/Adaptive/Custom now have distinct placement and styling policies; no arbitrary JS or chart options.
- Unified build gate checks schema, actual PPTX lint and content QA, preview count, SHA-256 evidence/policy, complete visual review and individual warning disposition; publish reruns checks.
- Kept legacy layouts and development CLI; added --slide ID.
- Added enterprise examples, negative tests, generated decks/review evidence and license notices.
- Compatibility changes: custom layout requires explicit custom mode, nonempty themeOverrides rejected, unknown properties and arbitrary overrides rejected, review warningDisposition now an object.
- Not implemented: independent visual model, external signed policy service, true binary slide patch, parallel agent orchestration, custom slide master import or image asset system.
## 0.2.0
Versioned build workflow, theme references, schema and visual QA; original 11 layouts and two themes.
