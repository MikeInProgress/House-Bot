# ADR-0001: Hybrid Parsing Architecture

**Date:** 2026-11-29
**Status:** Accepted – implementation pending
**Project:** House-Bot
**Component:** Parser V1.0

## Context

The initial OLX parser was implemented using Playwright, HTML card extraction, raw text processing and regular expressions.

This implementation successfully introduced:

- Website navigation
- Pagination detection
- Offer card extraction
- Basic offer parsing
- URL normalization
- Duplicate detection

However, several limitations were identified:

- Incorrect location extraction
- Incorrect property area extraction
- Dependency on the text layout of offer cards
- Limited access to structured property parameters
- Extensive use of regular expressions

Further investigation of the OLX website revealed multiple data sources, including DOM elements, JSON-LD and embedded application state.

The embedded application state is available in the original HTML source under:

`window.__PRERENDERED_STATE__`

This source provides access to additional structured property information.

## Considered Alternatives

| Approach | Decision |
|---|---|
| Raw text and regular expressions | Replace as primary source |
| DOM and CSS selectors | Use as future fallback |
| JSON-LD | Keep as an alternative source |
| Embedded SSR JSON | Selected as primary source |
| Direct REST API | Not selected; endpoint not confirmed |

## Decision

Introduce a hybrid parsing architecture.

Embedded SSR JSON will become the primary data source. DOM-based extraction using CSS selectors will be considered as a fallback mechanism.


                 HOUSE-BOT
                     |
                Playwright
                     |
              OlxScrapper
                     |
            +--------+--------+
            |                 |
       SSR JSON          DOM / CSS
      Primary source    Fallback source
            |                 |
            +--------+--------+
                     |
               OfferParser
                     |
                Validation
                     |
                   Offer
                     |
                  SQLite


## Expected Benefits

- Improved data extraction accuracy
- Access to additional property parameters
- Reduced dependency on regular expressions
- Improved data normalization
- Better separation of responsibilities
- Improved maintainability
- Support for future property filtering and price history

## Risks and Limitations

- Embedded application state is not a documented public API.
- OLX may change its internal JSON structure.
- The application state may be unavailable after JavaScript initialization.
- Availability across all pagination pages requires verification.
- The DOM fallback may provide fewer property parameters.

## Implementation Strategy

- Preserve the previous implementation in Git history.
- Extract the original HTTP response using Playwright.
- Locate the embedded application state.
- Decode the JSON structure.
- Validate the available offer data.
- Verify extraction across pagination pages.
- Refactor the existing OfferParser.
- Introduce a CSS-based fallback after validating the primary approach.
- Integrate persistent storage using SQLite.

## Conclusion

The hybrid parsing architecture is intended to provide richer and more reliable data extraction while maintaining a fallback mechanism in case the primary data source becomes unavailable.
