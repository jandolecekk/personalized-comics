# Recoverable edits

Run these commands yourself inside the installed skill. Use the existing private project path. Before changing the story, art, references or page order, save a revision. Give it a short, non-identifying label. Keep the revision ID with your handoff.

```sh
python3 scripts/history.py save "$PROJECT" --label "Before final panel revision"
python3 scripts/history.py list "$PROJECT"
python3 scripts/history.py restore "$PROJECT" "$REVISION"
```

Restore prints the path of a fresh sibling project. It checks each file against the saved digest and leaves the working project untouched. To undo one drawing, copy only the relevant PNG back from the recovered art directory after matching scenes by content. For a full rollback, continue in the recovered folder. Run plan and status again, review changed references and page transitions, then proof before exporting. Previous production approvals belong to the saved version. Confirm any reader approval separately.

History includes book.json, approved.json, font.ttf, notes.md, profiles.json, characters.json and files under art/, refs/, characters/ and profiles/. Store only intended comic material there. Empty subfolders, prompts, proofs, exports and external files are excluded. Copy needed references into refs/ instead of linking them. Work on one revision at a time and finish writes before saving.

Each project's .history/ stores unchanged content once. It contains **unencrypted private copies**, including old photos even if removed from the current book. Keep the entire folder outside public repositories and shared storage. Include history in any requested personal-data cleanup. It is local revision history, so loss of the project directory also loses its snapshots.
