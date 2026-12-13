# Python package map

[Project](../README.md) · [Live demo](../evidence/demo/README.md) · [Subnet](../subnet/README.md)

Only the two UI launchers remain at the repository root. Run the seven standalone tools from the repository root with the module commands below. New code imports the implementation from its owning package. For example, use `from bounty.ledger.service import Store` and `from bounty.protocol import ROOT`. The old internal names such as `import protocol` have moved. The UI launchers, Make targets and receipt paths stay the same.

| Responsibility | Implementation |
|---|---|
| Shared project root, contracts, serialization and digests | [protocol.py](protocol.py) |
| HTTP routes and workbench data | [desk.py](desk.py) and [browser assets](../web/) |
| SQLite transactions and order state | [ledger/service.py](ledger/service.py) |
| Payment allocation and certificate lifecycle | [ledger/rewards.py](ledger/rewards.py) and [ledger/certificate.py](ledger/certificate.py) |
| Local miner reports, review and offline verification | [audit/miner.py](audit/miner.py), [audit/validator.py](audit/validator.py), [audit/verify_receipt.py](audit/verify_receipt.py) |
| Archive projection, numerical scoring and derived answers | [math500](math500/) |
| Local synthetic examples, MATH trials and competitions | [orders](orders/) |
| Four-process protocol, development network and Yuma verification | [subnet](../subnet/) |
| Original Streamlit screens | [legacy](../legacy/) |

The workbench uses the local ledger for saved orders. The process-based competition uses [its own signed market](../subnet/market.py). Both use the same canonical serialization and frozen task inputs. The repository root is derived from [the shared protocol module](protocol.py), so starting a command from another working directory does not relocate its data.

## Run from the repository root

Use the [installation instructions](../README.md#try-it-locally) first.

| Command | Purpose |
|---|---|
| `./start.sh` or `python desk.py` | Start the workbench |
| `./start.sh --legacy` or `streamlit run app.py` | Open the original Streamlit application |
| `python -m bounty.orders.example` | Generate a synthetic order |
| `python -m bounty.math500.vsr_data --help` | Show options for verifying the pinned archive |
| `python -m bounty.math500.vsr` | Run the symbolic grader |
| `python -m bounty.orders.vsr_trial` | Run a complete math audit |
| `python -m bounty.orders.competition` | Compare miner strategies |
| `python -m bounty.audit.verify_receipt evidence/vsr/receipt.json` | Verify an exported local order |
| `python -m bounty.math500.worked_examples` | Reconstruct nine affected reference values |
| `python -m subnet.demo` | Start a fresh four-worker demonstration |
| `make check` | Check repository links, read back signed evidence and run tests |

To reproduce experiments, see [methods](../experiment/METHODS.md). For archived orders and measurement inputs, see the [evidence index](../evidence/README.md).
