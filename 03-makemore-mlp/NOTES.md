# Build 3: makemore (MLP)

## What I built
- a neural net that uses the previous 3 characters (block_size = 3) to predict the next one, based on the Bengio 2003 paper
- beats the bigram because it sees more context

## How it works
- embedding table C: every char gets a small learned vector (2 or 10 numbers)
- C[X] looks up embeddings for every example at once. shape (num_examples, 3, emb_size)
- .view(-1, 3 * emb_size) flattens the 3 vectors into one long row to feed the hidden layer
- hidden layer: tanh. output layer: 27 logits
- F.cross_entropy(logits, Y) = softmax + NLL in one step. faster and numerically safer than doing it by hand
- why embeddings beat one-hot: one-hot treats every char as equally different. embeddings are small learned vectors, so chars that behave alike end up close together and share what the model learns
- this is the idea behind vector search: turn text into vectors, find the nearest ones (e.g. "mask reveal" → matching clips)

## Training
- minibatches: each step uses 32 random examples instead of all of them. the gradient is noisier but each step is much faster
- learning rate finder: try exponentially spaced learning rates, plot loss, and pick where it drops best (~0.1). lower it later (~0.01) to fine-tune
- plotting the 2D embeddings showed similar chars clustering (e.g. vowels together). the model learned that on its own

## Train / dev / test (80 / 10 / 10)
- train: fit the weights
- dev: tune settings (layer size, embedding size, learning rate)
- test: check once at the very end, otherwise you start tuning to it
- overfitting = train loss much lower than dev loss. the model memorized instead of learning patterns
- my final dev loss: 2.784 (vs 2.454 for the bigram)
- overfitting fixes: more data, regularization ((W**2).mean() penalty), a smaller model, or stop training earlier
- adding neurons or a bigger embedding fixes UNDERFITTING (train and dev both high), not overfitting
- test set: the danger is me tuning to it, not the model memorizing it. that's what dev is for

## Bugs I hit
- computed emb outside the training loop → "backward through the graph a second time." it has to be recomputed every step
- built the dataset from words[:5] → tiny data, the model memorized it (overfitting)
- stale notebook state gave a weird loss (3.28) → Restart + Run All fixed it