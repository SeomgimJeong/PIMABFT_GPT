# Resource note for the frozen first run

The current user-approved run uses63 MC workers; its six pre-main controls run at most6 at once, within that bound. Both phases preserve CPU62 for other work.

The frozen first driver uses min(6,available CPUs) for its benchmark pool. A future --workers or core_config value below6 constrains the main pool but not this benchmark pool. Correct that management detail after this run completes and preserve the executed driver/hash before publishing a revision. Do not change active frozen sources to apply it retroactively. The current63-worker run and its scientific settings are unaffected.
