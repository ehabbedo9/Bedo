// Prints the takes as JSON for cut.py: what is shown and what the voice was asked to say.
import { BATCHES, text } from './script.mjs';
console.log(JSON.stringify(BATCHES.map(([id, who, items]) => [id, who, items.map((x) => ({ shown: x[0], said: text([x]) }))])));
