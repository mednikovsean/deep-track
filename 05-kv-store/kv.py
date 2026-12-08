import json
import os

class KVStore:
    def __init__(self, path):
        self.path = path

    def set(self, key, value):
       key_value_pair = [key, value]
       with open(self.path, "a", encoding="utf-8") as file:
           file.write(json.dumps(key_value_pair)+"\n")
           
            

    def get(self, key):
        result = None
        if os.path.exists(self.path): 
            with open(self.path, "r", encoding="utf-8") as file:
                for line in file:
                    stored_key, stored_value = json.loads(line)
                    if stored_key == key:
                        result = stored_value
                        
            
        return result
        
