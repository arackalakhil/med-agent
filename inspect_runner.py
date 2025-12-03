import inspect
try:
    from google.adk.runners import InMemoryRunner
    print("Methods of InMemoryRunner:")
    for name, member in inspect.getmembers(InMemoryRunner):
        if not name.startswith("_"):
            print(f"- {name}")
    
    print("\nSignature of __call__:")
    if hasattr(InMemoryRunner, '__call__'):
        print(inspect.signature(InMemoryRunner.__call__))
        print(inspect.getdoc(InMemoryRunner.__call__))
    else:
        print("No __call__ method")
except ImportError:
    print("Could not import google.adk.runners.InMemoryRunner")
except Exception as e:
    print(f"Error: {e}")
