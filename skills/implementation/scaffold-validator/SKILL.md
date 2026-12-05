---
name: scaffold-validator
description: Add boundary validation for a request using project conventions and behavior-focused tests.
---

# Scaffold Validator

Distinguish syntactic boundary validation from domain invariants. Reuse canonical error codes and avoid
database or network work in the validator unless the project contract requires it.

Complete when valid, missing, malformed, boundary, and nested input cases are asserted.
