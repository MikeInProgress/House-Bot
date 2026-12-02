                      HOUSE-BOT
                          │
                    Configuration
                          │
                   Data Acquisition
                          │
         ┌───────────────────────────── ───┼────────────────┐
         │                                 │
    REST API                             SSR JSON          DOM / CSS
    requests                            Playwright        Playwright
    PRIMARY                             FALLBACK 1        FALLBACK 2
    www.olx.pl/api/v1/offers            Future             Future
         │                │                │
         └────────────────└────────────────┼────────────────┘
                          │
                     OfferParser
                          │
                    Normalization
                          │
                      Validation
                          │
                        Offer
                          │
                    Deduplication
                          │
                        SQLite
