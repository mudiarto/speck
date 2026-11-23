---
id: $id
title: $title
status: active
origin: <bug link or reason>
---
# $title

## $id.1: <case name>
- covers: none           # a scenario ID with @rev; none for a spec gap (a question);
                         # test-only for an implementation detail on purpose
- level: unit            # unit | integration | e2e | manual
- GIVEN <starting state>
- WHEN <action>
- THEN <observable result>
