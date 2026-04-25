import Button from './Button';

interface ConfirmModalProps {
  isOpen: boolean;
  onClose: () => void;
  onConfirm: () => void;
  title: string;
  message: React.ReactNode;
  confirmText?: string;
  cancelText?: string;
  isDanger?: boolean;
}

export function ConfirmModal({
  isOpen,
  onClose,
  onConfirm,
  title,
  message,
  confirmText = "Sí, Confirmar",
  cancelText = "Cancelar",
  isDanger = true
}: ConfirmModalProps) {
  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black/60 backdrop-blur-sm z-50 flex items-center justify-center p-4 animate-in fade-in duration-200">
      <div className="bg-surface rounded-2xl p-6 max-w-md w-full shadow-2xl border border-border mt-10">
        <h3 className={`text-xl font-bold border-b border-border pb-4 mb-4 flex items-center gap-2 ${isDanger ? 'text-danger' : 'text-primary'}`}>
          {isDanger && '⚠️'} {title}
        </h3>
        <div className="text-text-muted mb-6">
          {message}
        </div>
        <div className="flex justify-end gap-3">
          <Button 
            type="button" 
            onClick={onClose} 
            className="bg-surface-2 text-text hover:bg-surface border border-border shadow-none"
          >
            {cancelText}
          </Button>
          <Button 
            type="button" 
            onClick={() => {
              onConfirm();
              onClose();
            }} 
            className={isDanger ? "bg-danger hover:bg-danger-hover text-white shadow-lg shadow-danger/20 border-0" : ""}
          >
            {confirmText}
          </Button>
        </div>
      </div>
    </div>
  );
}
