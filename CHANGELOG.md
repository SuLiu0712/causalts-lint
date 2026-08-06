# Changelog

This file records notable changes during the current v0.1 development cycle.
All v0.1 rules remain experimental.

## 0.1.1 - 2026-08-06

### Changed

- Improved first-user installation instructions.
- Added clearer CSV and split-manifest guidance.
- Clarified recommended CLI usage and documentation flow.

### Documentation

- Updated README, USER_GUIDE, CLI guide, and examples guide.

## 0.1.0 - 2026-08-05

### Added

- Quick Start documentation and a minimal experiment-declaration template.
- A detailed rule catalog for the eight registered v0.1 rules.
- Registry-driven rule descriptions, purposes, and check lists for Markdown reports.
- A Markdown report layout with Rule Summary, Rule Details, and Findings sections.
- Evidence and remediation/suggestion display in Markdown findings.

### Changed

- Rule Summary now presents each executed rule's ID, status, and description.
- Rule Details now explains the purpose and declared checks of each rule executed in the audit.
- Findings now present the problem, structured evidence, and suggested remediation.

### Testing

- Added and updated report-rendering tests.
- Added registry metadata coverage tests.
- Added an invalid-frequency report test using data that includes `prediction_time`.
