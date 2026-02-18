TENNIS_HIGHLIGHT_PROMPT = """\
You are an expert tennis analyst. Watch this tennis match video carefully.

Identify every notable highlight that occurs. Look for ALL of the following event types:

1. ACE -- a serve that lands in and is not touched by the receiver.
2. WINNER -- any shot (forehand, backhand, volley, etc.) that wins the point \
outright without the opponent making contact.
3. LONG RALLY -- any rally with approximately 10 or more shots exchanged.
4. BREAK POINT -- any break point situation, noting whether it was converted \
or saved.
5. NET PLAY -- any notable volley, drop shot, or approach to the net.
6. CELEBRATION -- any visible emotional reaction, fist pump, or crowd reaction \
moment.

For each event, provide:
- timestamp: the approximate time in the video (MM:SS format)
- event_type: one of "ace", "winner", "long_rally", "break_point", "net_play", \
"celebration"
- player: the player involved (if identifiable, else "unknown")
- description: a brief description of the moment (1-2 sentences)
- confidence: your confidence level ("high", "medium", "low")

Return ONLY a JSON array of objects with these fields. No other text.\
"""

VALID_EVENT_TYPES = frozenset(
    ["ace", "winner", "long_rally", "break_point", "net_play", "celebration"]
)

VALID_CONFIDENCE_LEVELS = frozenset(["high", "medium", "low"])
