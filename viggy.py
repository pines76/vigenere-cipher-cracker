import tkinter as tk
from tkinter import filedialog, messagebox
import string
from tkinter import ttk
import time
import threading
import nltk
import os
from nltk.corpus import words

# Ensure NLTK knows where to find the nltk_data directory
nltk.data.path.append(os.path.join(os.getcwd(), "nltk_data"))

# Download the NLTK word corpus if you don't have it already
nltk.download("words", download_dir=os.path.join(os.getcwd(), "nltk_data"))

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

def is_english(text):
    """
    Check if the entire decrypted text contains only valid English words.
    The decryption is valid only if all words in the text are valid.
    """
    words_in_text = text.split()
    # Check that all words are in the valid English dictionary
    return all(word.lower() in VALID_WORDS for word in words_in_text)

def crack_vigenere_cipher(ciphertext, dictionary, progress_bar, progress_label):
    """
    Try to crack the Vigenère cipher using a dictionary of possible keys.
    Updates the progress bar.
    """
    possible_decryptions = []
    
    total_keys = len(dictionary)
    
    for index, word in enumerate(dictionary):
        decrypted_text = vigenere_decrypt(ciphertext, word)
        
        # Only add to results if the entire decrypted text contains valid English words
        if is_english(decrypted_text):
            possible_decryptions.append((word, decrypted_text))
        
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
        for key, decrypted_text in results:
            result_text.insert("end", f"Key: {key} => {decrypted_text}\n")
    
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
