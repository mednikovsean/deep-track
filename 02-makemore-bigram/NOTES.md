# Build 2: makemore (bigram)

## What I built
- a character-level model trained on names.txt that predicts the next character using only the previous character
- two versions: a counting version and a neural net version. both end up at about the same loss

## Counting version
- 27 characters: a–z plus "." which marks the start and end of a name
- N is a 27x27 table of counts. row = current char, column = next char
- normalize each row to get probabilities: P = N / N.sum(1, keepdim=True)
- keepdim=True keeps the shape (27,1) so broadcasting divides each ROW by its own sum. without it, it divides the wrong way
- generating names: start at ".", sample the next char with torch.multinomial, repeat until "." comes out

## Loss
- negative log likelihood (NLL): take the probability the model gave the correct next char, take -log, average over all examples
- lower is better. my counting model got ~2.454
- random guessing = -log(1/27) ≈ 3.30, so anything below that means the model learned something
- smoothing: add 1 to every count (N+1) so no pair has probability 0, otherwise log(0) = infinite loss
- why 3.30: random guessing gives each char 1/27, and -log(1/27) = 3.30. it's the "knows nothing" baseline
- adding 1 = smoothing (not normalizing). it prevents log(0) = infinite loss

## Neural net version
- one-hot encode the input char (a 27-long vector with a single 1)
- one-hot @ W (27x27) = logits. this just picks out one row of W
- exp(logits) = fake counts, normalize the rows = probabilities. exp + normalize together = softmax
- shapes: rows = examples, columns = neurons
- trained with gradient descent and reached about the same loss as counting, so the net learned the same table
- regularization: adding (W**2).mean() to the loss pushes weights toward 0, which works like smoothing

## Bugs I hit
- P[ix2, ix2] instead of P[ix1, ix2] (used the same index twice)
- probs[x][y] used the input character as the row instead of the example position. fix: probs[torch.arange(n), ys]
- calling .item() on the loss broke the graph, so backward() couldn't flow