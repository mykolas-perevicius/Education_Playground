// Reuse the interpreter, but execute each submission with fresh globals.
// Stop terminates the entire worker, including any Python code still running.
let py;
self.onmessage = async ({data}) => {
  try {
    if (!py) {
      importScripts('runtime/pyodide.js');
      py = await loadPyodide({indexURL: new URL('runtime/', self.location.href).href});
    }
    py.globals.set('source', data.code);
    py.globals.set('cases', JSON.stringify(data.tests || []));
    postMessage({type: 'ready'});
    const result = py.runPython(`
import contextlib, io, json, traceback

class Output(io.StringIO):
    def write(self, text):
        if self.tell() + len(text) > 8192:
            raise OverflowError("Too much output. Try printing fewer lines.")
        return super().write(text)

def exercise():
    output = Output()
    scope = {"__name__": "__main__"}
    result = {}
    try:
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            exec(compile(source, "exercise.py", "exec"), scope)
            result["output"] = output.getvalue()
            for name, value, expected in json.loads(cases):
                if not callable(scope.get(name)):
                    result["issue"] = f"Keep the function named {name} so we can check it."
                    break
                if scope[name](value) != expected:
                    result["issue"] = f"Try {name}({value!r}). It should return {expected!r}. Check the rule inside your function."
                    break
    except BaseException as error:
        frames = [f for f in traceback.extract_tb(error.__traceback__) if f.filename == "exercise.py"]
        line = getattr(error, "lineno", None) or (frames[-1].lineno if frames else 1)
        result["error"] = f"{type(error).__name__} on line {line}: {str(error)[:250]}"
        result["syntax"] = isinstance(error, SyntaxError)
    return json.dumps(result)

exercise()
`);
    postMessage({type: 'result', ...JSON.parse(result)});
  } catch {
    postMessage({type: 'failure'});
  }
};
