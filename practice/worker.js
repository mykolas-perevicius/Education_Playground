// Reuse the interpreter, but execute each submission with fresh globals.
// Stop terminates the entire worker, including any Python code still running.
let py;
let sqlReady = false;
self.onmessage = async ({data}) => {
  try {
    if (!py) {
      importScripts('runtime/pyodide.js');
      py = await loadPyodide({indexURL: new URL('runtime/', self.location.href).href});
    }
    if (data.task) {
      if (!sqlReady) {
        await py.loadPackage('sqlite3');
        const response = await fetch('sql_engine.py');
        if (!response.ok) throw new Error('SQL engine unavailable');
        py.runPython(await response.text());
        sqlReady = true;
      }
      postMessage({type:'ready'});
      py.globals.set('submission', JSON.stringify(data));
      const result = py.runPython('json.dumps(run_sql(json.loads(submission)))');
      postMessage({type:'result', ...JSON.parse(result)});
      return;
    }
    py.globals.set('source', data.code);
    py.globals.set('cases', JSON.stringify(data.tests || []));
    postMessage({type: 'ready'});
    const result = py.runPython(`
import contextlib, io, json, traceback, math, sys, time

def explain(error):
    if isinstance(error, SyntaxError) and "expected ':'" in str(error):
        return "Add a colon at the end of the marked line to start the indented block."
    messages = {
        IndentationError: "Line up this block with its neighbors and indent the body by four spaces.",
        SyntaxError: "Check this line and the one above for a missing colon, quote or closing bracket.",
        NameError: "Check the spelling and define the name before using it.",
        TypeError: "Check which types you are combining, such as text and numbers.",
        IndexError: "Start counting at zero and stay below the length of the list.",
        KeyError: "Check that the dictionary has this key or use get() with a default.",
        ZeroDivisionError: "Check that the number you divide by is not zero.",
        ValueError: "Check that the value has the format the function expects.",
        AttributeError: "Check the object's type and the spelling of the name after the dot.",
        ImportError: "Use a built-in module available in this browser.",
        OverflowError: "Try smaller numbers or print fewer lines.",
        RecursionError: "Give your function a stopping point before calling itself again.",
    }
    for kind, message in messages.items():
        if isinstance(error, kind):
            return message
    return "Check the values on the marked line and try again."

class Output(io.StringIO):
    def write(self, text):
        if self.tell() + len(text) > 8192:
            raise OverflowError("Too much output. Try printing fewer lines.")
        return super().write(text)

def exercise():
    output = Output()
    result = {}
    def chart(values):
        bars = list(values)
        if len(bars) != 3 or any(type(n) not in (int, float) or not math.isfinite(n) or n < 0 for n in bars):
            result["bars"] = []
        else:
            result["bars"] = bars
    # WebKit may defer Worker.terminate() until WebAssembly yields. Bound
    # Python loops independently, including one-line loops, on a monotonic clock.
    deadline = time.monotonic() + 5
    ticks = 0
    def guard(frame, event, arg):
        nonlocal ticks
        if event == "call" and frame.f_code.co_filename != "exercise.py":
            return None
        ticks += 1
        if ticks % 512 == 0 and time.monotonic() >= deadline:
            raise TimeoutError("Stopped after 5 seconds. Does your loop have a way to end?")
        return guard

    scope = {"__name__": "__main__", "chart": chart}
    try:
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            sys.settrace(guard)
            exec(compile(source, "exercise.py", "exec"), scope)
            result["output"] = output.getvalue()
            for name, value, expected in json.loads(cases):
                if not callable(scope.get(name)):
                    result["issue"] = f"Keep the function named {name} so we can check it."
                    break
                answer = scope[name](value)
                if name in ("Box", "Square"):
                    if not isinstance(scope[name], type):
                        result["issue"] = f"Define {name} as a class so it can create objects."
                        break
                    answer = answer.size if name == "Box" else answer.area()
                if answer != expected:
                    result["issue"] = f"Try {name}({value!r}). It should return {expected!r}. Check the rule inside your function."
                    break
    except BaseException as error:
        frames = [f for f in traceback.extract_tb(error.__traceback__) if f.filename == "exercise.py"]
        line = getattr(error, "lineno", None) or (frames[-1].lineno if frames else 1)
        reason = error.msg if isinstance(error, SyntaxError) else str(error)
        result["error"] = f"{type(error).__name__} on line {line}: {reason[:250]}"
        result["line"] = line or 1
        result["help"] = explain(error)
    finally:
        sys.settrace(None)
    return json.dumps(result)

exercise()
`);
    postMessage({type: 'result', ...JSON.parse(result)});
  } catch {
    postMessage({type: 'failure'});
  }
};
