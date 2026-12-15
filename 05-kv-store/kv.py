import json
import os

class KVStore:
    def __init__(self, path):
        self.path = path
        self.index = {}
        self._load_index()
        self.file = open(self.path, "ab")

    def set(self, key, value):
       key_value_pair = [key, value]
       record = (json.dumps([key, value]) + "\n").encode("utf-8")
       self.file.seek(0, os.SEEK_END)
       offset = self.file.tell()
       self.file.write(record)
       self.file.flush()                  # push it to disk so get() can read it
       self.index[key] = offset

    def delete(self, key):
        key_value_pair = [key, None]
        record = (json.dumps(key_value_pair)+"\n").encode("utf-8")
        self.file.write(record)
        self.file.flush()
        self.index.pop(key, None)
                
    def get_by_scan(self, key):
        result = None
        if os.path.exists(self.path): 
            with open(self.path, "rb") as file:
                for line in file:
                    stored_key, stored_value = json.loads(line.decode("utf-8"))
                    if stored_key == key:
                        result = stored_value   
        return result
    
    def get(self, key):
        result = None
        if key not in self.index:
            return result
        else:
            with open(self.path, "rb") as file:
                file.seek(self.index[key])
                line = file.readline()
                stored_key, stored_value = json.loads(line.decode("utf-8"))
                result = stored_value
        return result

    def compact(self):
        tmp_path = self.path + ".tmp"
        new_index = {}
        with open(tmp_path, "wb") as file:
            for key in self.index:
                value = self.get(key)
                offset = file.tell()
                new_index[key] = offset
                key_value_pair = [key, value]
                record = (json.dumps(key_value_pair)+"\n").encode("utf-8")
                file.write(record)
        self.file.close()                      # NEW: let go of the old file
        os.replace(tmp_path, self.path)
        self.file = open(self.path, "ab")      # NEW: open the new file
        self.index = new_index


    def _load_index(self):
        if not os.path.exists(self.path): 
            return
        else:
            with open(self.path, "rb") as file:
                offset = 0
                for line in file:
                    if not line.endswith(b"\n"):
                        break
                    key, value = json.loads(line.decode("utf-8"))
                    if value is not None:
                        self.index[key] = offset
                    else:
                        self.index.pop(key, None)
                    offset += len(line)
            with open(self.path, "r+b") as file:
                file.truncate(offset)
                
    def close(self):
        self.file.close()




        
