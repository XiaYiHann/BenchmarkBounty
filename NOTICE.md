# Attribution and scope

Benchmark Bounty contributors release their original software and documentation under the [MIT License](LICENSE). External datasets, model weights, dependencies, names and marks retain their own terms. This project is independent of the benchmark authors, model developers and Bittensor.

## Archive replay

- [VSR-MATH500-Qwen2.5-7B-Rollouts](https://huggingface.co/datasets/YYYYYYibo/VSR-MATH500-Qwen2.5-7B-Rollouts/tree/5a3c3bff7c1aa0a0d9679ad1bd2f1a206d3e81de), by YYYYYYibo on Hugging Face. The dataset card marks the archive Apache-2.0. The [license text](licenses/Apache-2.0.txt) accompanies this distribution. The archive author describes its match flag as a preliminary text comparison and recommends regrading for equivalence.
- We verified record identity and reference fields against [MATH-500](https://huggingface.co/datasets/HuggingFaceH4/MATH-500/tree/6e4ed1a2a79af7d8630a6b768ec859cb5af4d3be) from HuggingFaceH4. See also [Hendrycks et al., Measuring Mathematical Problem Solving With the MATH Dataset](https://arxiv.org/abs/2103.03874).
- Changes made here include filtering for scalar answers, extracting pairs of short numerical expressions, adding source line digests, indexing records and computing our own decisions. The compact projection, differences and local receipts are derived audit artifacts. They exclude the full problem set, worked solutions and model reasoning. The measured differences concern our chosen numerical policy.

## New generations

- [SevenAIGmbH/MATH-lighteval](https://huggingface.co/datasets/SevenAIGmbH/MATH-lighteval/tree/0530c78699ea5e8eb5530600900e1f328b48acad), marked MIT by the dataset card. We use its test split for sampling. The compact public projection contains row indices, hashes, numerical final-answer fields and completion metadata.
- [Qwen/Qwen3-8B](https://huggingface.co/Qwen/Qwen3-8B) was used locally. [Model file digests](evidence/vsr/model.sha256) identify the checkpoint used. No model weights or full responses are distributed.

## Other components

[Math-Verify](https://github.com/huggingface/Math-Verify), the [Bittensor SDK](https://github.com/opentensor/bittensor) and [Streamlit](https://github.com/streamlit/streamlit) are installed separately. The [research notes](evidence/README.md) distinguish third-party statistics from our own tests. A separate script replays a public HKUST negative-only set on request. The negative examples are not included here.

Original motion graphics are built with [Remotion](https://www.remotion.dev/license). Its runtime has separate licensing conditions. Building the presentation or film requires the corresponding JavaScript packages. The Python MVP runs independently.
