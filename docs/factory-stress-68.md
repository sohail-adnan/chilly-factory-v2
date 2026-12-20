# Factory stress proof (#68)
Three overlapping pull requests, disjoint paths, opened together.
Patch approval: identical patch hash survives rebase offsets; changed
patch, omitted head, and mismatched head fail closed.
Staging lock: one concurrency group staging-deploy-test2,
cancel-in-progress false; simultaneous dispatches queue, never cancel,
each deploy and smoke must succeed.
Metrics tokens and human minutes unknown unless measured.
