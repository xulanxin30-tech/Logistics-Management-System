# Internal Release v0.1

## Project

Logistics Management System

## Release Version

The `v0.1` tag points to commit `0093de1`. Use this snapshot for repeatable
test results.

## Release Type

Internal Pre-release

## Overview

This is the first internal release of the Logistics Management System.

## Purpose

This release is prepared for internal testing and review.

## Testing

The automated build and test workflow passed for `0093de1`.

1. Start the source snapshot above with Python 3 and Node.js 22.12 or later. Set `LMS_DB_PATH` to a new SQLite file in an existing directory so the stock checks start from the seed data. On Windows, run `.\start.ps1` from the repository root. [Setup on Windows, macOS and Linux](../../README.md#operation-guide)
2. Sign in with the local demo account (`demo` / `demo123`). In Waybills, create a waybill for two units of `TECH-WM-001`. Check that it appears in Orders and that Inventory falls from 120 to 118. Mark the shipment as in transit and check that stock stays at 118.
3. Record the tested commit, steps, expected and actual results when reporting feedback. [QA test cases and evidence fields](../ui/docs/test/test-cases.md)

## Notes

This is an early development version and is not intended for production use.
