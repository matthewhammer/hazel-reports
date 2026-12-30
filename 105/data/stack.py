"""Report 105. Keep item IDs stable so bookmarks and review threads still work."""
from pathlib import Path
import json
HERE = Path(__file__).parent
GH = "https://github.com/hazelgrove/hazel"
BUILD = "https://build.hazel.org/{branch}/"
BUILDS = json.loads((HERE / "builds.json").read_text())
PARTS = []
def part(pr, title, summary, review, coverage, tests):
    n = len(PARTS)+1
    PARTS.append(dict(part=n, pr=pr, title=title, summary=summary, review=review,
                      coverage=coverage, tests=tests, **BUILDS[str(n)]))
def test(id, title, steps, expect, sample=None):
    return dict(id=id, title=title, steps=steps, expect=expect, sample=sample)

part(3447, "Built-in controls", "A slider changes the program you are editing.",
     "Cyrus accepted the remaining completion and re-evaluation costs for Part 1 (F65). A drag test can tell us about responsiveness, but it cannot resolve those measurements.",
     "HazelDOM tests cover rendering and event conversion. Check focus and the feel of a drag yourself.", [
test("p1-slider-emotion","Drag, undo, redo","Choose Documentation → Livelits. Move the number slider, then the emotion slider. Release, undo once and redo once.",
     "The number and face follow the controls. Note how far one undo travels and whether a drag feels jerky."),
test("p1-tab-focus","Move between a control and source","Focus the slider. Try an arrow, Tab and Escape. Click in the surrounding program and type a digit.",
     "Only the intended control or editor receives each key. Watch where the caret returns.")])

part(3452,"HTML that edits itself","A button can replace the HTML expression that drew it.",
     "Part 2 uses a dedicated HTML projector. The remaining design question (F41) is whether to use a library-defined HTML livelit instead. Here, a handler can use built-ins and its own arguments. It cannot call helpers from the surrounding program.",
     "In the compiled projector at af513a636, one click reached both a child and its parent in Chromium and Firefox. The parent saw the child’s update. Three successive rewrites kept an annotated sibling stable. A button returning Text(1) stayed usable and produced no edits. Check the preview revision before comparing results.", [
test("p2-counter","Count five clicks","Choose Documentation → Projectors. Find the HTML counter, click + five times, then undo three times.",
     "Starting at 0, you should see 5 and then 2. Record any lost click or unexpectedly large undo."),
test("p2-quote-text","Try an unsupported quotation mark","Paste the sample into Scratch. Paste the whole phrase <code>say &quot;hi&quot;</code> into the input in one action. Then try replacing the input contents with <code>hello</code> in one paste.",
     "The first paste should explain that a string literal cannot hold a double quote and keep the program intact. The second should show hello. Undo should restore the input.","input")])

part(3453,"Define a livelit","A definition gives a model a meaning before there is a graphical control.",
     "Model data must be closed. A function model can use its parameter, but it cannot call a livelit defined outside the model. Use a typed splice for a reference to the surrounding program. Randomized tests now cover definition edits, undo, probe identity and cached versus fresh results. The evaluator and program-entry tests now generate user-defined livelits. A separate local integration with #3705 also exercises the shared generator from #3637. That change still awaits the choice of PR base.",
     "UserLivelits tests exercise type errors, expansion and use-site dependencies. Judge whether the diagnostics lead you to the right edit.", [
test("p3-define-dbl","Double a number","Paste the program. Change the final 3 to 4, then remove and restore the multiplier.",
     "The result starts at 6 and becomes 8. A temporary error should disappear once the expression is complete.","double"),
test("p3-slider-name","Try a built-in name","In a fresh Scratch slot, type <code>let ^slider = {</code> slowly. Pause at the space after the name.",
     "Typing a space after the name should leave the definition intact. A slider in expression position should still expand.")])

part(3456,"A slider defined in Hazel","The program supplies the view, update and expansion. One action should change both the control and the result.",
     "An invalid initial model should leave the name in the text. HTML buttons and computed labels share a check for shadowed built-ins. A model that captures an outer livelit should show an error before you click.",
     "Projector tests exercise initialization, refusal and recovery. Browser observation checks keyboard focus and the visible result.", [
test("p4-pct-drag","Move the percentage slider","Paste the sample. Press Tab or click to focus the slider. Use Right Arrow once from 25. Drag it back and forth, then undo.",
     "The percentage and the result below agree. Check whether the thumb tracks the pointer and whether undo moves the two values together.","slider"),
test("p4-new-use","Start from the default","Keep the definition above. Replace the final projected use with <code>^pct</code> and press Space.",
     "A new slider starts at 50, the value returned by init. The earlier 25 came from the explicit use.")])

part(3443,"Editable code in a control","A splice is a place for an expression that can use names from the surrounding program.",
     "The model here is a single SpliceRef. The view receives the reference and uses it to place an editor. If a view places the same splice twice, only the first placement gets a caret. The second shows a diagnostic.",
     "In the preview, changing x + 2 to x + 4 changed the result from 3 to 5. Undo and redo kept the same editor. The parser still marks parenthesized candidates before it knows the model type. The type checker and editor use the declared splice fields to decide which can be edited.", [
test("p5-splice-edit","Compare the box with its result","Paste the sample. Click immediately after the 2 inside the cell, press Backspace, then type 4. Undo twice and redo twice.",
     "The result should move from 3 to 5. One undo leaves a hole. Two restore the 2 and the result 3. Check that typing stays inside the cell. If you see ? instead of the original cell, record the build revision and tooltip.","splice"),
test("p5-table-reload","Reload a table cell","Use a disposable table in Documentation → B2T2. Enter <code>1 + 2</code> in one cell and leave another unfinished. Record both before reloading.",
     "Check whether the original expressions, holes and caret positions survive. Save any work elsewhere first."),
test("p5-caret-routing","Find the boundary of a cell","In an editable table cell or working splice, click the middle, the last character and just outside. Type a digit at each position and undo.",
     "One caret should appear and only its owner should change. Say which edge misdirected a key.")])

part(3444,"Compiled and interpreted views","Run the same slider with the JavaScript compiler enabled and disabled.",
     "A moving slider alone cannot tell you which engine ran. In the browser console, inspect <code>globalThis.hazelJit.counts</code> after each edit. The compiled view and update counts should increase only while compilation is on.",
     "The generated slider tests compare the text written by both engines and check that both compiled counters advance. Some other controls can still fall back to interpretation, including handlers that capture a whole number whose numeric type is unknown.", [
test("p6-toggle","Compare the two modes","Paste the slider in Scratch. Open Settings and search for Compiled livelits under Developer. Start with it on. Press Right Arrow on the slider, switch compilation off and press Right Arrow again, then turn compilation back on and repeat.",
     "The label and result should move together from 25 to 26, 27 and 28. In a fresh preview, the compiled update count went from 0 to 1, stayed at 1, then reached 2.","slider")])

part(3445,"Data outside the source","A button writes a stored count. A query reads it back into the result.",
     "On a value typed Query(T), q.period reads the answer’s period field, even through an alias like Live(a) = Query(a). On an ordinary record, q.period reads the record’s own field. Try giving those fields different values.",
     "In fresh browser sessions the button and result advanced together from 1 to 2 to 3 for q.n and for q.period both directly and through Live(a). The view compiled and updates ran in the interpreter. The interrupted refresh below remains a separate manual check.", [
test("p7-live-query","Interrupt a refresh","In a fresh session paste the counter. Click its numbered button once. Wait for the result. Click again and immediately add a space in the program.",
     "Both start at 1. The button should advance on each click and the query should catch up. Record a stale value that persists after the evaluation finishes.","query"),
test("p7-reload","Separate source from stored state","Record the count after three clicks. Reload and compare the source, button and result.",
     "The store lives outside the source. Record whether the count resets to its initializer and whether the two readings agree.")])

part(2873,"Actions and mutable state","Updates can run JavaScript actions that change a model.",
     "Scoped runs now use a private copy on the first array or field write (F20). Tests cover saved reads and undo after a preview. Use disposable examples. A working button cannot establish isolation.",
     "Tests cover a rejected update after an array write and a rejected initialization after a foreign write. A private run still cannot execute editor commands such as foreign_new, even when lift_in accepts them (F28).", [
test("p8-view-only-error","Recover from a bad view","Start from the counter below. Change the view’s uppercase Pure to lowercase pure. Inspect the diagnostic and then undo.",
     "The view requires a view command. Check whether the message points to the mistake and the restored button works."),
test("p8-js-update","Count with an action","Paste the sample. Click the button five times and then once slowly.",
     "Starting at 1, look for 6 and then 7. Note missed clicks and any delay between the button and result.","action")])

def game(name):
    url = GH + "/blob/" + BUILDS["9"]["head"] + "/hazel-programs/docs/livelits/" + name + "-aside.hz"
    return f'Open <a href="{url}">{name}-aside.hz</a>, copy the raw file and paste it into a blank Scratch slot. '
part(3446,"Games","Games combine rendering, controls and state. Use this preview for play testing.",
     "Check the preview commit link. Paste the linked example again for the Pinball fade fix from 468e04851. After the first frame, turn on Hazel plays and advance two frames to see the strike fade. Part 9 includes Part 8 at 940a123fa and lacks its later replay fixes.",
     "Game tests exercise source and evaluation. Keyboard feel, frame pacing and time to first interaction need a person.", [
test("p9-gnome-dig","Dig and advance a frame",game("gnome-dig")+"Start a game, click the ground, use the arrow keys and press the frame control several times.",
     "The gnome should respond while the board has focus. Record time to the first usable board separately from time per step."),
test("p9-pinball","Try Pinball",game("pinball")+"Wait for the board. Click New Game, then Frame twice. Look for 0 seconds followed by about 0.0167. Click Next Board. Compare the board name and seconds with the surrounding result. Look for Starfield in history and a count of one. Click Frame and Next Board again. Expect Volcano above Starfield and a count of two. A manual row should show Sim +m:ss in every zone. Try the flippers. After a game ends, note the row count, enable Make History and advance one frame. The board should change and the row count should stay the same until another game finishes.",
     "Record the first stage that fails, whether paste, type checking, drawing or input. Copy any budget message exactly.")])

CROSS = [
test("x-nothing-tried","Compare two builds","Run the slider first in Part 4 and then Part 6 using fresh Scratch slots.","Record both revisions and the first action where they differ."),
test("x-ref-slow-parse","Time a reference page","Open Documentation → Livelits with the console visible. Reopen it once.","Record delays and any SLOW PARSE line separately. A parser fallback alone does not mean the example failed."),
test("x-load-time","Separate startup from editing","Use a fresh browser session. Time navigation to the first editable hole and then the first paste to its result.","Record browser and machine, build revision and both intervals. Keep warm repeats separate.")]
