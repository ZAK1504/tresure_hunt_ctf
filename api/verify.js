const ANSWERS = require("./_answers.json");

function normalizeInput(raw) {
  let cleaned = String(raw || "").trim().toUpperCase();
  // Support optional CTF{WORD} or FLAG{WORD} wrappers
  const match = cleaned.match(/^(?:CTF|FLAG)\{(.+)\}$/);
  if (match) {
    cleaned = match[1].trim();
  }
  return cleaned;
}

module.exports = (req, res) => {
  if (req.method !== "POST") {
    res.setHeader("Allow", "POST");
    return res.status(405).json({ correct: false, message: "Method not allowed" });
  }

  let body = req.body;
  if (typeof body === "string") {
    try {
      body = JSON.parse(body);
    } catch {
      return res.status(400).json({ correct: false, message: "Invalid JSON body" });
    }
  }

  const { id, answer } = body || {};
  const entry = ANSWERS[id];
  if (!entry) {
    return res.status(404).json({ correct: false, message: "Unknown challenge ID" });
  }

  const submitted = normalizeInput(answer);
  const expected = normalizeInput(entry.answer);

  if (submitted && submitted === expected) {
    return res.status(200).json({
      correct: true,
      message: entry.clue_message || "CORRECT! Show this to your Clue Master."
    });
  }

  return res.status(200).json({
    correct: false,
    message: "WRONG! Double-check your decoding and try again."
  });
};
