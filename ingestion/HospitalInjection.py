import json


class HostpitalInjection():
    def __init__(self, file_path:str):
        self.file = file_path
        self.required_fields = ["a", "b"]
    
    def _load(self):
        try:
            self.data = json.load(self.file)
        except Exception:
            ""
    
    def _validate(self, records:list):
        valid_entries = []
        missing_fields = []
        for r in records:
            for f in self.required_fields:
                if f not in r:
                    missing_fields.append(r)
                    # hier dann in monitoring db speichern
                else:
                    valid_entries.append(r)
        
        
    
    def _transform(self):
        ""

    def _ingest(self):
        ""
    
    def start(self):
        ""