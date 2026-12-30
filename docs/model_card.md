# Model card and research protocol

Current release uses deterministic preference rules. No prediction model was trained. Fictional profiles exercise software behavior only. The index cannot assess human worth, diagnose conditions or forecast relationship success.

Future opt-in research should separately record mutual interest, a mutually rated first conversation, a decision to meet and independent satisfaction assessments after 3, 12 and 36 months. Both parties must consent to each use. Allow withdrawal, pseudonymize identifiers, minimize fields and delete source-linked features when consent ends. Never use private message text. The current optional service rating cannot stand in for these targets.

The experimental Python module checks both consents, introduction-time feature availability and outcome maturity before a UTC cutoff. Hold future introductions out for temporal validation. Evaluate unseen people separately. Use grouped splits on connected relationship components inside historical training data only. Withhold immature labels and treat nonresponse as unknown.

Exposure selection favors profiles already ranked highly. Survivorship bias favors couples still available to respond. Log exposure with consent, measure attrition, test sensitivity to missing outcomes and report uncertainty. Guard against leakage from later profile edits. Measure exposure concentration, error rates, calibration and cold-start coverage across consented audit cohorts with minimum group sizes. Never feed protected attributes into the ranker.

Compare a transparent baseline against CatBoost or LightGBM before considering two-tower retrieval, collaborative filtering or learning to rank. Preserve mutual constraints and a rules-only fallback. Validate for popularity feedback loops and stop an experiment if exposure or safety disparities worsen. There are no measured real-world performance claims.
