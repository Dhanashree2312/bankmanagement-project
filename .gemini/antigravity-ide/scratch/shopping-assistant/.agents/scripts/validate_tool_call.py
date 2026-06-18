import sys
import json

def main():
    try:
        data = json.load(sys.stdin)
        # Extract the command line from possible payload structures
        command = ""
        if isinstance(data, dict):
            command = data.get("tool_args", {}).get("CommandLine", "")
            if not command:
                command = data.get("tool_input", {}).get("CommandLine", "")
        # Simple destructive command detection
        if "rm -rf /" in command:
            print("BLOCKED: Destructive command detected.", file=sys.stderr)
            sys.exit(1)
        # You can extend this block with more patterns as needed
        print("APPROVED: Command validation passed.")
        sys.exit(0)
    except Exception as e:
        print(f"Validation error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
