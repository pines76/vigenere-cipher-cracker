import tkinter as tk
from tkinter import filedialog, messagebox
import string
from tkinter import ttk
import time
import threading
import nltk
from nltk.corpus import words

# Download the NLTK word corpus if you don't have it already
nltk.download("words")

# A set of valid English words from the NLTK corpus
VALID_WORDS = set(words.words())

def vigenere_decrypt(ciphertext, key):
    """
    Decrypt the ciphertext using the Vigenère cipher and the given key.
    """
    decrypted_text = []
    key_index = 0
    key = key.lower()  # Ensure the key is lowercase
    
    for char in ciphertext:
        if char in string.ascii_letters:
            shift = ord(key[key_index % len(key)]) - ord('a')
            if char.islower():
                decrypted_char = chr((ord(char) - ord('a') - shift) % 26 + ord('a'))
            else:
                decrypted_char = chr((ord(char) - ord('A') - shift) % 26 + ord('A'))
            decrypted_text.append(decrypted_char)
            key_index += 1
        else:
            decrypted_text.append(char)  # Non-alphabetic characters remain the same
    
    return ''.join(decrypted_text)

def is_english(text, min_valid_ratio=0.7):
    """
    Check if a portion of the decrypted text contains valid English words.
    Returns True if the ratio of valid words is above a threshold (e.g., 70%).
    """
    words_in_text = text.split()
    valid_word_count = sum(1 for word in words_in_text if word.lower() in VALID_WORDS)
    valid_ratio = valid_word_count / len(words_in_text) if words_in_text else 0
    return valid_ratio >= min_valid_ratio

def crack_vigenere_cipher(ciphertext, dictionary, progress_bar, progress_label):
    """
    Try to crack the Vigenère cipher using a dictionary of possible keys.
    Updates the progress bar.
    """
    possible_decryptions = []
    
    total_keys = len(dictionary)
    
    for index, word in enumerate(dictionary):
        decrypted_text = vigenere_decrypt(ciphertext, word)
        
        # Check if it's close to valid English
        if is_english(decrypted_text, min_valid_ratio=0.7):
            possible_decryptions.append((word, decrypted_text, 1.0))  # Full match
        
        # If not fully valid English, show "almost right" answers
        else:
            valid_word_count = sum(1 for word in decrypted_text.split() if word.lower() in VALID_WORDS)
            valid_ratio = valid_word_count / len(decrypted_text.split()) if decrypted_text.split() else 0
            if valid_ratio >= 0.5:  # At least 50% valid words
                possible_decryptions.append((word, decrypted_text, valid_ratio))  # Partial match
        
        # Update progress bar
        progress = (index + 1) / total_keys * 100
        progress_bar['value'] = progress
        progress_label.config(text=f"Cracking... {int(progress)}%")
        root.update_idletasks()
    
    return possible_decryptions

def load_dictionary():
    """
    Open a file dialog to load a dictionary of possible keys.
    """
    filepath = filedialog.askopenfilename(filetypes=[("Text files", "*.txt")])
    if filepath:
        try:
            with open(filepath, 'r') as file:
                dictionary = file.read().splitlines()
                return dictionary
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load dictionary file: {e}")
    return []

def on_crack_button_click():
    """
    Handle the event when the 'Crack Cipher' button is clicked.
    Run decryption in a separate thread to avoid blocking the GUI.
    """
    ciphertext = ciphertext_entry.get("1.0", "end-1c").strip()
    dictionary = load_dictionary()
    
    if not ciphertext:
        messagebox.showwarning("Input Error", "Please enter ciphertext.")
        return
    
    if not dictionary:
        messagebox.showwarning("Dictionary Error", "Please load a dictionary file.")
        return
    
    # Disable the button while processing
    crack_button.config(state=tk.DISABLED)
    
    # Start a new thread to crack the cipher
    threading.Thread(target=crack_and_display_results, args=(ciphertext, dictionary), daemon=True).start()

def crack_and_display_results(ciphertext, dictionary):
    """
    Function to run the decryption and update the GUI with results.
    This runs in a separate thread.
    """
    # Create the progress bar and label for feedback
    progress_bar = ttk.Progressbar(root, length=400, mode='determinate')
    progress_label = tk.Label(root, text="Cracking... 0%")
    
    progress_bar.pack(pady=5)
    progress_label.pack(pady=5)
    
    # Crack the cipher
    results = crack_vigenere_cipher(ciphertext, dictionary, progress_bar, progress_label)
    
    # Display results
    result_text.delete(1.0, "end")  # Clear previous results
    if not results:
        result_text.insert("end", "No valid decryptions found.")
    else:
        for key, decrypted_text, validity in results:
            validity_percent = int(validity * 100)
            result_text.insert("end", f"Key: {key} => {decrypted_text[:200]}... (Valid: {validity_percent}%)\n")
    
    # Re-enable the button after processing
    root.after(0, lambda: crack_button.config(state=tk.NORMAL))

# Create the main window
root = tk.Tk()
root.title("Vigenère Cipher Cracker")

# Create and place widgets
ciphertext_label = tk.Label(root, text="Enter Ciphertext:")
ciphertext_label.pack(pady=5)

ciphertext_entry = tk.Text(root, height=5, width=40)
ciphertext_entry.pack(pady=5)

crack_button = tk.Button(root, text="Crack Cipher", command=on_crack_button_click)
crack_button.pack(pady=5)

progress_label = tk.Label(root, text="Cracking... 0%")
progress_label.pack(pady=5)

# Add a progress bar
progress_bar = ttk.Progressbar(root, length=400, mode='determinate')
progress_bar.pack(pady=5)

result_label = tk.Label(root, text="Decryption Results:")
result_label.pack(pady=5)

result_text = tk.Text(root, height=10, width=50)
result_text.pack(pady=5)

# Run the main loop
root.mainloop()
