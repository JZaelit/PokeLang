# PokeLang 🎮

A Pokémon-battle-themed interpreted programming language written in Python. Every program is a trainer battle — variables are Pokémon, conditions are challenges, and functions are battle moves.

## Running a Program

```bash
python3 pokedex.py your_program.poke
```

## Language Syntax

### Variables (Declarations)

| Type | Keyword | Example |
|------|---------|---------|
| Integer (Fire) | `wild Fire X appeared!` | `wild Fire hp appeared!` |
| String (Grass) | `wild Grass X appeared!` | `wild Grass name appeared!` |
| Boolean (Electric) | `wild Electric X appeared!` | `wild Electric alive appeared!` |
| Float (Water) | `wild Water X appeared!` | `wild Water speed appeared!` |

### Assignment

```
X is level 42.
name is level "Pikachu".
alive is level True.
```

### Output

```
"Hello, world!" used Roar!
hp used Roar!
```

### String Interpolation

Use `{varname}` inside any string to embed a variable's value:

```
"Your Pokémon {name} has {hp} HP remaining!" used Roar!
```

### Arithmetic Operators

| Operator | Symbol | Example |
|----------|--------|---------|
| Addition | `Plus` | `a Plus b` |
| Subtraction | `Minus` | `a Minus b` |
| Multiplication | `Times` | `a Times b` |
| Division | `DivBy` | `a DivBy b` |
| Modulo | `Confusion` | `a Confusion b` |

```
result is level a Plus b.
```

### Conditionals

```
Battle Start! hp is stronger than 0 {
  "Still fighting!" used Roar!
Or else {
  "Fainted..." used Roar!
End Battle!
```

### Loops

```
Trainer Ash wants to battle! count is weaker than 10 {
  count used Roar!
  count is level count Plus 1.
Pokemon, I choose you!
```

### Functions

Define with `Move`, call by name:

```
Move Greet(name) {
  "Hello, {name}!" used Roar!
Learned!

Greet("Ash").
```

Return a value with `send out`:

```
Move Square(n) {
  wild Fire result appeared!
  result is level n Times n.
  send out result.
Learned!

wild Fire area appeared!
area is level Square(4).
area used Roar!
```

### Comparison Operators

| Condition | Meaning |
|-----------|---------|
| `X is stronger than Y` | X > Y |
| `X is weaker than Y` | X < Y |
| `X is equal to Y` | X == Y |
| `X is not equal to Y` | X != Y |
| `X is at least Y` | X >= Y |
| `X is at most Y` | X <= Y |

### Logical Operators

```
not alive         # negation
```

### Comments

```
# This is a comment
```

## Sample Programs

| File | Description |
|------|-------------|
| `hello_world.poke` | Hello World and basic output |
| `counter.poke` | While loop counting |
| `fizzbuzz.poke` | Classic FizzBuzz using modulo |
| `functions.poke` | Defining and calling functions with return values |
| `arithmetic.poke` | All five arithmetic operators |
| `else_demo.poke` | If/else blocks and nested conditionals |
| `interpolation.poke` | String interpolation with `{varname}` |
| `comparison.poke` | Comparison and boolean operators |
| `level_up.poke` | Loop with accumulator pattern |

## Running the Test Suite

```bash
python3 -B test_pokedex.py -v
```

32 tests covering: variable declarations, all types, arithmetic, functions, return values, else blocks, string interpolation, the `not` operator, line numbers in error messages, and all comparison operators.

## Website

Open `website/pokelang_retro.html` in any browser — no server required.

Features:
- **Live Editor** — write and run `.poke` code directly in the browser (full JS interpreter)
- **Battle Animation** — Trainer Red sprite with HP bar and attack effects
- **Pokédex Docs** — all 20+ commands as a flipbook reference
- **Gym Badge Challenges** — 8 coding challenges that auto-detect when your solution is correct
- **Example Library** — 8 programs you can load and run with one click
- **Theme Switcher** — Pokéball Red, Dark, and Game Boy Green themes
- **Professor Oak Tips** — rotating syntax hints every 8 seconds

## Project Structure

```
PokeLang/
├── pokedex.py              # Interpreter
├── test_pokedex.py         # Test suite (32 tests)
├── hello_world.poke        # Sample: Hello World
├── counter.poke            # Sample: Loop counter
├── fizzbuzz.poke           # Sample: FizzBuzz
├── functions.poke          # Sample: Functions & return values
├── arithmetic.poke         # Sample: Arithmetic operators
├── else_demo.poke          # Sample: If/else blocks
├── interpolation.poke      # Sample: String interpolation
├── comparison.poke         # Sample: Comparisons
├── level_up.poke           # Sample: Accumulator loop
├── website/
│   ├── pokelang_retro.html # Interactive website
│   └── *.png / *.jpg       # Sprites and logo
└── PokeLang_Presentation.pptx
```

## Error Messages

Errors include the line number and a Pokémon-themed message:

```
PokeLang Error on line 7: Name 'hp' not declared — use 'wild Fire hp appeared!' first
```
