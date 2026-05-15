# TODO

- [x] Fix IntegrityError UNIQUE constraint failed: cases_case.case_no when creating cases.
- [x] Investigate how case_no is generated and why duplicates can occur when selecting Office = 'all'.
- [x] Update Case.save()/case_no generation to ensure uniqueness (atomic increment / collision retry).
- [x] Add defensive retry on IntegrityError during create.
- [ ] Run manual test: /create/ with office='all' (HR, Planning, Regional) and with single office.
- [ ] If you still see duplicates, add a lightweight sequence table (per-year+quarter) and re-run.


