# 🧙‍♂️ Backend Wizards — Stage 1: String Analyzer Service

Welcome to **Stage 1** of the Backend Wizards Challenge!  
This project implements a **RESTful API** that analyzes strings and stores their computed properties using **Python + Flask**.

---

## ✨ Overview

This API receives strings, analyzes them, and returns various computed properties such as:

- **length** — Number of characters  
- **is_palindrome** — Whether the string reads the same forward and backward (case-insensitive)  
- **unique_characters** — Count of distinct characters  
- **word_count** — Number of words separated by whitespace  
- **sha256_hash** — SHA-256 hash of the string  
- **character_frequency_map** — A map of each character’s occurrence count  

All analyzed strings are stored in memory (or a JSON file, optional) for retrieval and filtering.

---

## ⚙️ Tech Stack

- **Language:** Python 3.10+
- **Framework:** Flask
- **Libraries:**  
  - `Flask` — for building the REST API  
  - `hashlib` — for computing SHA-256 hashes  
  - `datetime` — for timestamps  
  - `json` — for file storage (optional)
  - `re` — for simple natural language parsing  

---

## 🚀 API Endpoints

### 1️⃣ Create / Analyze a String
**POST** `/strings`

**Request:**
```json
{ "value": "racecar" }
