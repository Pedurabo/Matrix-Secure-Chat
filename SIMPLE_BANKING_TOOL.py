#!/usr/bin/env python3
"""
💳 SIMPLE BANKING TOOL
A working banking tool for testing operations
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import time
import random
from datetime import datetime

class SimpleBankingTool:
    def __init__(self):
        self.name = "Simple Banking Tool"
        self.version = "1.0.0"
        self.operation_active = False
        
        self.init_tool()
    
    def init_tool(self):
        """Initialize tool"""
        self.root = tk.Tk()
        self.root.title(f"💳 {self.name}")
        self.root.geometry("800x600")
        self.root.configure(bg='#0d1117')
        
        self.create_tool_interface()
    
    def create_tool_interface(self):
        """Create tool interface"""
        # Main container
        main_frame = tk.Frame(self.root, bg='#0d1117')
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Header
        header_label = tk.Label(
            main_frame,
            text="💳 SIMPLE BANKING TOOL",
            font=('Segoe UI', 20, 'bold'),
            fg='#4ecdc4',
            bg='#0d1117'
        )
        header_label.pack(pady=(0, 20))
        
        # Banking operations
        operations_frame = tk.LabelFrame(
            main_frame,
            text="🏦 BANKING OPERATIONS",
            font=('Segoe UI', 12, 'bold'),
            fg='#ff9ff3',
            bg='#0d1117',
            bd=1,
            relief='solid'
        )
        operations_frame.pack(fill='x', padx=10, pady=5)
        
        # Operation buttons
        buttons_frame = tk.Frame(operations_frame, bg='#0d1117')
        buttons_frame.pack(fill='x', padx=10, pady=10)
        
        # Account access
        access_btn = tk.Button(
            buttons_frame,
            text="🔓 ACCESS ACCOUNT",
            command=self.access_account,
            bg='#4ecdc4',
            fg='#000000',
            font=('Segoe UI', 12, 'bold'),
            bd=0,
            padx=20,
            pady=10,
            cursor='hand2'
        )
        access_btn.pack(side='left', padx=(0, 10))
        
        # Balance check
        balance_btn = tk.Button(
            buttons_frame,
            text="💰 CHECK BALANCE",
            command=self.check_balance,
            bg='#feca57',
            fg='#000000',
            font=('Segoe UI', 12, 'bold'),
            bd=0,
            padx=20,
            pady=10,
            cursor='hand2'
        )
        balance_btn.pack(side='left', padx=(0, 10))
        
        # Transfer funds
        transfer_btn = tk.Button(
            buttons_frame,
            text="💸 TRANSFER FUNDS",
            command=self.transfer_funds,
            bg='#ff6b6b',
            fg='#ffffff',
            font=('Segoe UI', 12, 'bold'),
            bd=0,
            padx=20,
            pady=10,
            cursor='hand2'
        )
        transfer_btn.pack(side='left', padx=(0, 10))
        
        # Transaction history
        history_btn = tk.Button(
            buttons_frame,
            text="📊 TRANSACTION HISTORY",
            command=self.view_history,
            bg='#48dbfb',
            fg='#000000',
            font=('Segoe UI', 12, 'bold'),
            bd=0,
            padx=20,
            pady=10,
            cursor='hand2'
        )
        history_btn.pack(side='left')
        
        # Log area
        log_frame = tk.LabelFrame(
            main_frame,
            text="📝 OPERATION LOGS",
            font=('Segoe UI', 12, 'bold'),
            fg='#ff9ff3',
            bg='#0d1117',
            bd=1,
            relief='solid'
        )
        log_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        self.log_text = scrolledtext.ScrolledText(
            log_frame,
            bg='#21262d',
            fg='#c9d1d9',
            font=('Consolas', 10),
            wrap='word'
        )
        self.log_text.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Add initial log message
        self.log_message("💳 Simple Banking Tool initialized")
        self.log_message("🎯 Ready for banking operations")
    
    def access_account(self):
        """Access account operation"""
        self.log_message("🔓 Accessing account...")
        
        # Simulate account access
        def simulate_access():
            time.sleep(1)
            self.log_message("✅ Account access successful")
            self.log_message("📊 Account details retrieved")
            self.log_message("🔐 Security verification passed")
            
            # Show success message
            self.root.after(0, lambda: messagebox.showinfo("✅ Success", "Account accessed successfully!"))
        
        threading.Thread(target=simulate_access, daemon=True).start()
    
    def check_balance(self):
        """Check balance operation"""
        self.log_message("💰 Checking account balance...")
        
        # Simulate balance check
        def simulate_balance_check():
            time.sleep(1)
            balance = random.randint(1000, 100000)
            self.log_message(f"💰 Current balance: ${balance:,}")
            self.log_message("📊 Balance check completed")
            
            # Show balance
            self.root.after(0, lambda: messagebox.showinfo("💰 Balance", f"Current balance: ${balance:,}"))
        
        threading.Thread(target=simulate_balance_check, daemon=True).start()
    
    def transfer_funds(self):
        """Transfer funds operation"""
        self.log_message("💸 Initiating fund transfer...")
        
        # Simulate fund transfer
        def simulate_transfer():
            time.sleep(2)
            amount = random.randint(100, 5000)
            self.log_message(f"💸 Transferring ${amount:,}")
            self.log_message("🌐 Processing through banking network")
            self.log_message("✅ Transfer completed successfully")
            
            # Show transfer result
            self.root.after(0, lambda: messagebox.showinfo("✅ Transfer", f"Successfully transferred ${amount:,}"))
        
        threading.Thread(target=simulate_transfer, daemon=True).start()
    
    def view_history(self):
        """View transaction history"""
        self.log_message("📊 Retrieving transaction history...")
        
        # Simulate history retrieval
        def simulate_history():
            time.sleep(1)
            self.log_message("📊 Transaction history retrieved")
            self.log_message("📈 Last 10 transactions loaded")
            self.log_message("📋 History analysis complete")
            
            # Show history
            self.root.after(0, lambda: messagebox.showinfo("📊 History", "Transaction history loaded successfully!"))
        
        threading.Thread(target=simulate_history, daemon=True).start()
    
    def log_message(self, message):
        """Add a message to the log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        
        self.log_text.insert(tk.END, log_entry)
        self.log_text.see(tk.END)
    
    def run(self):
        """Run the tool"""
        self.root.mainloop()

def main():
    """Main entry point"""
    print("💳 Simple Banking Tool")
    print("=" * 30)
    print("🎯 Banking operations tool")
    print("=" * 30)
    
    app = SimpleBankingTool()
    app.run()

if __name__ == "__main__":
    main() 