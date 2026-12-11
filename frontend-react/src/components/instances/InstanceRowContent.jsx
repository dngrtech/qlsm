import { useState } from 'react';
import { Zap, Users } from 'lucide-react';
import StatusIndicator from '../StatusIndicator';
import InstanceActionsMenu from '../InstanceActionsMenu';
import PendingChangesModal from './PendingChangesModal';
import { isLanRateForcedOn } from '../../utils/lanRateCompatibility';

export default function InstanceRowContent({
    inst,
    host,
    pollableStatuses,
    serverStatus,
    onOpenDetails,
    onOpenLiveStatus,
    onRestart,
    onDelete,
    onStop,
    onStart,
    onToggleLanRate,
    onEditConfig,
    onViewLogs,
    onViewChatLogs,
    onViewMinqlxLogs,
    onOpenRcon,
}) {
    // QLSM runs minqlxtended hosts at 99k, so the Rate column must not read 25k
    // while the details modal reads Enabled for the same instance.
    const lanRateOn = inst.lan_rate_enabled
        || isLanRateForcedOn({
          runtime: inst.host_runtime ?? host?.runtime ?? null,
          runtime_forces_lan_rate: inst.host_runtime_forces_lan_rate ?? host?.runtime_forces_lan_rate,
        });
    const [pendingOpen, setPendingOpen] = useState(false);
    const isUpdated = inst.status?.toLowerCase() === 'updated';

    return (
        <>
            <button
                onClick={() => onOpenDetails(inst.id)}
                className="instance-name-cell truncate pl-2 text-left text-sm font-medium text-blue-600 hover:underline dark:text-blue-400"
                title={inst.name}
            >
                {inst.name}
            </button>
            <span
                className="instance-hostname-cell truncate text-[13px] text-theme-secondary"
                style={{ gridColumn: 'span 2' }}
                title={inst.hostname}
            >
                {inst.hostname || '—'}
            </span>
            <span className="instance-port-cell font-mono text-[13px] text-theme-secondary">
                {inst.port}
            </span>
            <span
                className={`instance-rate-cell flex items-center gap-1 text-[12px] font-mono font-semibold ${lanRateOn
                    ? 'text-[var(--accent-warning)]'
                    : 'text-theme-muted'
                    }`}
            >
                {lanRateOn && <Zap size={12} />}
                {lanRateOn ? '99k' : '25k'}
            </span>
            <span className="instance-players-cell flex items-center gap-1.5" title="View live status">
                {serverStatus
                    ? (
                        <button
                            onClick={() => onOpenLiveStatus(inst.id)}
                            className={`live-status-toggle flex items-center justify-center gap-1 w-[62px] py-0.5 rounded border text-[11px] font-mono tabular-nums transition-colors focus:outline-none focus:ring-2 focus:ring-[var(--accent-primary)] focus:ring-offset-1 focus:ring-offset-[var(--surface-base)] ${(serverStatus.players?.length ?? 0) > 0
                                    ? 'border-[var(--accent-primary)]/50 bg-[var(--accent-primary)]/10 text-[var(--accent-primary)] hover:bg-[var(--accent-primary)]/20'
                                    : 'border-theme-strong bg-theme-elevated text-theme-primary hover:bg-black/10 dark:hover:bg-white/10'
                                }`}
                        >
                            <Users size={12} className={(serverStatus.players?.length ?? 0) > 0 ? 'text-[var(--accent-primary)]' : 'text-theme-muted'} />
                            {serverStatus.players?.length ?? 0}/{serverStatus.maxplayers ?? '?'}
                        </button>
                    )
                    : <span className="text-[13px] font-mono text-theme-muted px-2 py-0.5">—</span>
                }
            </span>
            <div className="instance-status-cell flex items-center gap-4">
                {isUpdated ? (
                    <button
                        type="button"
                        onClick={() => setPendingOpen(true)}
                        className="rounded-full focus:outline-none focus:ring-2 focus:ring-[var(--accent-info)]"
                        title="Restart required - show pending changes"
                        aria-label="Show pending changes"
                    >
                        <StatusIndicator
                            status={inst.status}
                            pollableStatuses={pollableStatuses}
                        />
                    </button>
                ) : (
                    <StatusIndicator
                        status={inst.status}
                        pollableStatuses={pollableStatuses}
                    />
                )}
                {pendingOpen && (
                    <PendingChangesModal
                        isOpen={pendingOpen}
                        onClose={() => setPendingOpen(false)}
                        instance={inst}
                        onRestart={(id, name) => onRestart(id, name)}
                    />
                )}
                {['running', 'updated'].includes(
                    inst.status?.toLowerCase()
                ) &&
                    host.ip_address &&
                    inst.port && (
                        <a
                            href={`steam://run/282440//%20+connect%20${host.ip_address}:${inst.port}`}
                            className="btn-connect"
                        >
                            <Zap size={12} /> Connect
                            <span className="connect-tooltip">
                                connect {host.ip_address}:{inst.port}
                            </span>
                        </a>
                    )}
            </div>
            <div className="instance-actions-cell flex justify-end">
                <InstanceActionsMenu
                    instance={{
                        ...inst,
                        host_id: host.id,
                        host_ip: host.ip_address,
                        host_os_type: host.os_type,
                    }}
                    handleRestart={(id, name) => onRestart(id, name)}
                    handleDelete={(id, name) => onDelete(id, name)}
                    handleStop={(id, name) => onStop(id, name)}
                    handleStart={(id, name) => onStart(id, name)}
                    handleToggleLanRate={() =>
                        onToggleLanRate(
                            inst.id,
                            inst.name,
                            inst.lan_rate_enabled
                        )
                    }
                    onOpenEditConfigModal={(instance) => onEditConfig(instance)}
                    onViewInstanceDetails={() => onOpenDetails(inst.id)}
                    onViewLogs={() => onViewLogs(inst)}
                    onViewChatLogs={() => onViewChatLogs(inst)}
                    onViewMinqlxLogs={() => onViewMinqlxLogs(inst)}
                    onOpenRconConsole={(instance) =>
                        onOpenRcon({
                            ...instance,
                            host_id: host.id,
                            host_ip: host.ip_address,
                        })
                    }
                    POLLABLE_INSTANCE_STATUSES={pollableStatuses}
                />
            </div>
        </>
    );
}
