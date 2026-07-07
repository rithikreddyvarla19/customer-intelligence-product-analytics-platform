# Sample Data

Generate synthetic customer, subscription, transaction, interaction, clickstream, and product usage extracts:

```bash
python src/generate_synthetic_data.py
```

Output:

```text
sample_data/generated/raw/
├── customers.csv
├── subscriptions.csv
├── transactions.csv
├── customer_interactions.csv
├── clickstream_events.csv
└── product_usage_events.csv
```

The synthetic data includes realistic annoyances:

- Trial users who never become paid.
- Customers with multiple subscriptions over time.
- Clickstream events before identity resolution.
- Product usage bursts followed by silence.
- Support interactions with negative sentiment before churn.

TODO: add a tiny deterministic fixture for CI that includes one customer for each lifecycle state.
