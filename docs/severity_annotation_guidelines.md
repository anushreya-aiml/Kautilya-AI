
# Kautilya AI - Severity Annotation Guidelines

## Purpose

This document defines the project's initial five-level incident severity
annotation standard for training and evaluating the severity prediction model.

These levels are project-defined and are not official government classifications.

## Severity Levels

| Level | Name | Description |
|---|---|---|
| 1 | Very Low | Minor localized incidents with negligible disruption. |
| 2 | Low | Limited damage or disruption requiring small-scale assistance. |
| 3 | Moderate | Multiple households or communities affected; organized response required. |
| 4 | High | Extensive damage, significant displacement, or urgent rescue required. |
| 5 | Critical | Major threat to life, casualties, widespread destruction, or overwhelmed emergency response. |

## Annotation Principles

1. Evaluate actual consequences, not just the disaster type.
2. Consider injuries, casualties, displacement, and affected population.
3. Consider infrastructure damage and disruption to essential services.
4. Consider geographic spread and emergency response requirements.
5. Do not assign critical severity based only on dramatic language.
6. Do not assume missing information means low severity.
7. Record ambiguous cases for human review.

## Limitations

- The initial dataset contains only 50 records.
- Labels are currently synthetic and require further expert review.
- Severity boundaries are qualitative and may overlap.
- Model predictions must not replace professional emergency assessment.
