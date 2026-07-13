import { useState, type KeyboardEvent } from "react";

import Button from "../common/Button";
import Spinner from "../common/Spinner";

interface ChatInputProps {
  onSend: (message: string) => void;
  isSending: boolean;
}

export default function ChatInput({ onSend, isSending }: ChatInputProps) {
  const [value, setValue] = useState("");

  function submit() {
    const message = value.trim();
    if (!message || isSending) return;
    onSend(message);
    setValue("");
  }

  function handleKeyDown(e: KeyboardEvent<HTMLInputElement>) {
    if (e.key === "Enter") {
      e.preventDefault();
      submit();
    }
  }

  return (
    <div className="flex gap-2 border-t border-slate-200 p-2">
      <input
        type="text"
        className="flex-1 rounded-md border border-slate-300 px-2 py-1.5 text-sm focus:border-slate-500 focus:outline-none"
        placeholder="Describe interaction..."
        value={value}
        onChange={(e) => setValue(e.target.value)}
        onKeyDown={handleKeyDown}
        disabled={isSending}
      />
      <Button variant="primary" onClick={submit} disabled={isSending || !value.trim()}>
        {isSending ? <Spinner /> : "Log"}
      </Button>
    </div>
  );
}
