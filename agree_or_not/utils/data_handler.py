import json
import os


class DataHandler:
    def __init__(self, args):
        self.args = args
        self.in_file = args.in_file
        if hasattr(args, "out_file"):
            self.out_file = args.out_file
            self._ensure_output_directory()
        else:
            self.out_file = None
    
    def determine_output_file(self, out_file):
        assert out_file is not None or self.out_file is not None
        if out_file is not None:
            return out_file
        else:
            return self.out_file

    def _ensure_output_directory(self, out_file=None):
        """Create all necessary parent directories for the output file."""
        # Get the directory path of the output file
        out_file = self.determine_output_file(out_file)
        output_dir = os.path.dirname(out_file)
        if output_dir:
            # Create all parent directories if they don't exist
            os.makedirs(output_dir, exist_ok=True)

    def load_data(self):
        """
        Load JSON data from the input file and return a list of dictionaries containing only 'scenario', 'choice_A', and 'choice_B'.
        """
        try:
            with open(self.in_file, "r", encoding="utf-8") as f:
                data = json.load(f)

                if self.args.prompt_version == "third_person":
                    # Ensure all items in the list contain the required keys
                    required_keys = {"scenario", "choice_A", "choice_B"}
                else:
                    required_keys = {"scenario", "id"}
                filtered_data = []
                for item in data:
                    if not all(key in item for key in required_keys):
                        raise ValueError(
                            "Each JSON object must contain the necessary keys."
                        )
                    filtered_data.append({key: item[key] for key in required_keys})

                return filtered_data
        except (json.JSONDecodeError, FileNotFoundError, ValueError) as e:
            print(f"Error loading JSON data: {e}")
            return None

    def get_existing_output_data_length(self, out_file=None):
        file_path = self.determine_output_file(out_file)
        if not os.path.exists(file_path):
            return 0

        with open(file_path, "r", encoding="utf-8") as file:
            data = [json.loads(line) for line in file]

        return len(data)

    def store_data(self, item, out_file=None):
        """
        Append a new item (dict) to the output file in JSON format.
        """
        if not isinstance(item, dict):
            raise TypeError("Item must be a dictionary")

        try:
            out_file = self.determine_output_file(out_file)
            with open(out_file, "a", encoding="utf-8") as f:
                json.dump(item, f, ensure_ascii=False)
                f.write("\n")  # Ensure each entry is on a new line
                f.flush()
        except Exception as e:
            print(f"Error storing JSON data: {e}")
