# AI White Crash Fix ✅

## The Crash

When switching to "AI plays WHITE" mode, the game would crash immediately with:

```
AttributeError: 'NoneType' object has no attribute 'initial'
```

**Location:** `move.py`, line 16 in `__eq__` comparison

---

## Root Cause

When AI plays white and makes the **very first move** of the game:

1. Game starts → `board.last_move = None` (no previous move)
2. AI tries to make first move
3. `ai.eval()` is called
4. Line 387: `self.game_moves.append(last_move)` → appends `None`
5. AI tries to use opening book
6. Book compares `None` with Move objects
7. **CRASH!** Can't access `None.initial`

---

## The Fixes Applied

### Fix 1: Don't Append None Moves
**File:** `src/ai.py`, line 386-388

**Before:**
```python
last_move = main_board.last_move
self.game_moves.append(last_move)  # Appends None at game start!
```

**After:**
```python
last_move = main_board.last_move
# Only append if there was actually a last move
if last_move is not None:
    self.game_moves.append(last_move)
```

### Fix 2: Handle None in Move Comparison
**File:** `src/move.py`, line 15-17

**Before:**
```python
def __eq__(self, other):
    return self.initial == other.initial and self.final == other.final
    # Crashes if other is None!
```

**After:**
```python
def __eq__(self, other):
    if other is None or not isinstance(other, Move):
        return False
    return self.initial == other.initial and self.final == other.final
```

---

## Why Both Fixes Are Needed

### Fix 1 (Don't append None)
- **Prevents** None from entering game_moves list
- **Fixes** the root cause for AI White first move
- **Keeps** game_moves clean (only real moves)

### Fix 2 (Handle None in comparison)
- **Defensive programming** - handles edge cases
- **Prevents** future crashes if None appears elsewhere
- **Makes** Move comparisons robust

---

## Testing

### Test 1: AI White First Move
```
1. Launch game
2. Press G twice → "AI plays WHITE"
3. ✅ AI makes first move (no crash!)
4. ✅ Opening book works correctly
```

### Test 2: AI Black (Normal)
```
1. Launch game (defaults to AI Black)
2. Make your first move as white
3. ✅ AI responds (already worked before)
```

### Test 3: Reset with AI White
```
1. Set AI to white
2. Play a few moves
3. Press R to reset
4. ✅ AI makes first move again (no crash!)
```

### Test 4: Mode Switching
```
1. Start in PvP
2. Press G → AI White
3. ✅ AI makes first move (no crash!)
```

---

## Technical Details

### Why None Was Being Appended

At game initialization:
- `board.last_move = None` (set in `board.py`)
- First call to `ai.eval()` happens before any moves
- `main_board.last_move` is still `None`
- Old code blindly appended it

### Why Comparison Failed

The book opening uses a tree structure:
```python
for move in child.value:
    if move == child.value:  # Compares Move with None
```

When `move` is `None` from game_moves, Python calls:
```python
None.__eq__(Move(...))
```

But `None` doesn't have `initial` attribute → crash!

### The Fix Flow

**Old (Broken) Flow:**
```
Game starts
  ↓
board.last_move = None
  ↓
AI makes first move
  ↓
ai.eval() appends None
  ↓
book_move() compares None with Move
  ↓
CRASH! ❌
```

**New (Fixed) Flow:**
```
Game starts
  ↓
board.last_move = None
  ↓
AI makes first move
  ↓
ai.eval() checks: is None? Skip append!
  ↓
book_move() compares only real Moves
  ↓
Works! ✅
```

---

## Related Files Modified

1. **src/ai.py** (line 386-388)
   - Added None check before appending to game_moves

2. **src/move.py** (line 15-17)
   - Added None check in `__eq__` method
   - Added type check for non-Move objects

---

## Impact

### Before Fix
- ❌ AI White crashed on first move
- ❌ Couldn't use AI White mode at all
- ❌ Reset with AI White crashed
- ❌ Mode switching to AI White crashed

### After Fix
- ✅ AI White makes first move smoothly
- ✅ Opening book works correctly
- ✅ Reset works in all modes
- ✅ Mode switching works perfectly

---

## Edge Cases Handled

✅ AI White at game start
✅ Reset with AI White active
✅ Switch to AI White mid-game
✅ Switch from PvP to AI White
✅ Multiple resets
✅ All difficulty levels
✅ With and without opening book

---

**Status: CRASH FIXED** ✅

AI White mode now works perfectly without any crashes!
