import {
  DndContext,
  KeyboardSensor,
  PointerSensor,
  closestCorners,
  useDroppable,
  useSensor,
  useSensors,
} from "@dnd-kit/core";
import {
  SortableContext,
  arrayMove,
  sortableKeyboardCoordinates,
  useSortable,
  verticalListSortingStrategy,
} from "@dnd-kit/sortable";
import { CSS } from "@dnd-kit/utilities";
import {
  Activity as ActivityIcon,
  AlertCircle,
  ArrowDownWideNarrow,
  ArrowUpRight,
  Bug,
  CalendarDays,
  Check,
  CheckCheck,
  ChevronDown,
  CircleHelp,
  Clock3,
  Code2,
  Filter,
  Layers3,
  LogOut,
  MessageCircle,
  Plus,
  Search,
  Settings2,
  Shield,
  Sparkles,
  UserRound,
  UsersRound,
  X,
  Zap,
} from "lucide-react";
import { useCallback, useEffect, useMemo, useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

import { api, clearTokens, saveTokens } from "./api.js";

const DEMO_PASSWORD = import.meta.env.VITE_DEMO_PASSWORD || "DemoPass123!";
const COLUMNS = [
  { id: "backlog", title: "Backlog", tone: "slate" },
  { id: "in_progress", title: "In progress", tone: "blue" },
  { id: "code_review", title: "Code review", tone: "violet" },
  { id: "done", title: "Done", tone: "green" },
];
const PRIORITIES = ["low", "medium", "high", "critical"];
const STATUS_TITLES = Object.fromEntries(COLUMNS.map(({ id, title }) => [id, title]));
const TYPE_ICON = { bug: Bug, feature: Sparkles, chore: Settings2 };

function initials(user) {
  const name = user?.display_name || user?.username || "?";
  return name
    .split(/\s+/)
    .slice(0, 2)
    .map((part) => part[0])
    .join("")
    .toUpperCase();
}

function formatDate(value) {
  if (!value) return null;
  return new Date(`${value}T00:00:00`).toLocaleDateString(undefined, {
    month: "short",
    day: "numeric",
  });
}

function Avatar({ user, size = "" }) {
  return (
    <span className={`avatar ${size}`} title={user?.display_name || user?.username || "Unassigned"}>
      {initials(user)}
    </span>
  );
}

function AuthScreen({ onLogin }) {
  const [registering, setRegistering] = useState(false);
  const [form, setForm] = useState({ username: "", email: "", password: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(event) {
    event.preventDefault();
    setError("");
    setBusy(true);
    try {
      if (registering) {
        await api.register(form);
      }
      const tokens = await api.login({ username: form.username, password: form.password });
      saveTokens(tokens);
      onLogin();
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setBusy(false);
    }
  }

  async function demoLogin() {
    setError("");
    setBusy(true);
    try {
      const tokens = await api.login({ username: "demo", password: DEMO_PASSWORD });
      saveTokens(tokens);
      onLogin();
    } catch (requestError) {
      setError("Demo workspace unavailable. Run the backend demo seed command first.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="auth-page">
      <div className="auth-card">
        <a className="brand auth-brand" href="#" aria-label="Shipboard home">
          <span className="brand-mark"><Layers3 size={19} /></span>
          <span>shipboard</span>
        </a>
        <div className="auth-copy">
          <span className="eyebrow"><span className="live-dot" /> YOUR TEAM, IN SYNC</span>
          <h1>{registering ? "Make room to ship." : "Good work starts here."}</h1>
          <p>One calm place to catch bugs, make progress, and get great work over the line.</p>
        </div>
        <form className="auth-form" onSubmit={submit}>
          <label>
            Username
            <input
              autoComplete="username"
              required
              value={form.username}
              onChange={(event) => setForm({ ...form, username: event.target.value })}
              placeholder="Your username"
            />
          </label>
          {registering && (
            <label>
              Email address
              <input
                type="email"
                autoComplete="email"
                required
                value={form.email}
                onChange={(event) => setForm({ ...form, email: event.target.value })}
                placeholder="you@company.com"
              />
            </label>
          )}
          <label>
            Password
            <input
              type="password"
              autoComplete={registering ? "new-password" : "current-password"}
              required
              minLength={registering ? 8 : undefined}
              value={form.password}
              onChange={(event) => setForm({ ...form, password: event.target.value })}
              placeholder="At least 8 characters"
            />
          </label>
          {error && <div className="form-error"><AlertCircle size={15} />{error}</div>}
          <button className="button button-primary button-wide" disabled={busy}>
            {busy ? "One moment…" : registering ? "Create your account" : "Sign in"}
            <ArrowUpRight size={16} />
          </button>
        </form>
        {!registering && (
          <button className="button button-demo button-wide" onClick={demoLogin} disabled={busy}>
            <Sparkles size={16} /> Explore the demo workspace
          </button>
        )}
        <p className="auth-switch">
          {registering ? "Already have an account?" : "New to Shipboard?"}{" "}
          <button onClick={() => { setError(""); setRegistering(!registering); }}>
            {registering ? "Sign in" : "Create an account"}
          </button>
        </p>
        <div className="auth-note"><Shield size={14} /> Your team workspace stays private.</div>
      </div>
      <div className="auth-aside">
        <div className="aside-glow" />
        <div className="aside-copy">
          <span className="aside-label">THE LITTLE THINGS ADD UP</span>
          <h2>Fewer loose ends.<br /><em>More shipped.</em></h2>
          <p>Give every issue a home, every update a thread, and every teammate a clear next step.</p>
          <div className="aside-board">
            <div className="mini-card"><span className="mini-bug">BUG-24</span><strong>Checkout hangs on slow connections</strong><span className="mini-pill">In progress</span></div>
            <div className="mini-card mini-card-shift"><span className="mini-feature">FEAT-31</span><strong>Invite teammates to a project</strong><span className="mini-pill mini-done">✓ Shipped</span></div>
          </div>
        </div>
        <span className="aside-foot">BUILT FOR SMALL TEAMS WITH BIG PLANS</span>
      </div>
    </main>
  );
}

function SortableTicket({ ticket, onOpen }) {
  const TypeIcon = TYPE_ICON[ticket.issue_type] || CircleHelp;
  const { attributes, listeners, setNodeRef, transform, transition, isDragging } = useSortable({
    id: String(ticket.id),
    data: { ticket },
  });
  const style = {
    transform: CSS.Transform.toString(transform),
    transition,
    opacity: isDragging ? 0.4 : 1,
  };
  const overdue = ticket.due_date && new Date(`${ticket.due_date}T23:59:59`) < new Date() && ticket.status !== "done";

  return (
    <article
      ref={setNodeRef}
      style={style}
      className="ticket-card"
      {...attributes}
      {...listeners}
      onClick={() => onOpen(ticket)}
      onKeyDown={(event) => {
        if (event.key === "Enter") onOpen(ticket);
      }}
      role="button"
      tabIndex={0}
      aria-label={`Open ${ticket.title}`}
    >
      <div className="ticket-topline">
        <span className={`type-label type-${ticket.issue_type}`}><TypeIcon size={13} />{ticket.issue_type}</span>
        <span className={`priority-mark priority-${ticket.priority}`} title={`${ticket.priority} priority`}>
          <Zap size={13} fill="currentColor" />
        </span>
      </div>
      <h3>{ticket.title}</h3>
      {ticket.description && <p className="ticket-description">{ticket.description.split("\n")[0].replace(/^#+\s*/, "")}</p>}
      <div className="ticket-footer">
        <div className="ticket-meta">
          {ticket.due_date && <span className={`ticket-due ${overdue ? "is-overdue" : ""}`}><CalendarDays size={13} />{formatDate(ticket.due_date)}</span>}
          {ticket.comments_count > 0 && <span className="comment-count"><MessageCircle size={13} />{ticket.comments_count}</span>}
        </div>
        <Avatar user={ticket.assignee} />
      </div>
    </article>
  );
}

function BoardColumn({ column, tickets, onOpen, onCreate }) {
  const { setNodeRef, isOver } = useDroppable({ id: column.id, data: { status: column.id } });
  return (
    <section className={`board-column column-${column.tone} ${isOver ? "column-over" : ""}`} ref={setNodeRef}>
      <header className="column-heading">
        <div><span className="column-indicator" /><h2>{column.title}</h2><span className="column-count">{tickets.length}</span></div>
        <button className="icon-button column-add" onClick={() => onCreate(column.id)} aria-label={`Add ticket to ${column.title}`}><Plus size={16} /></button>
      </header>
      <SortableContext items={tickets.map((ticket) => String(ticket.id))} strategy={verticalListSortingStrategy}>
        <div className="column-cards">
          {tickets.map((ticket) => <SortableTicket key={ticket.id} ticket={ticket} onOpen={onOpen} />)}
          {tickets.length === 0 && <div className="empty-column">Drop an issue here, or <button onClick={() => onCreate(column.id)}>create one</button></div>}
        </div>
      </SortableContext>
    </section>
  );
}

function TicketDialog({ ticket, project, members, onClose, onSave, onDelete, notify }) {
  const [form, setForm] = useState(() => ({
    title: ticket?.title || "",
    description: ticket?.description || "",
    priority: ticket?.priority || "medium",
    issue_type: ticket?.issue_type || "bug",
    status: ticket?.status || "backlog",
    assignee_id: ticket?.assignee?.id || "",
    due_date: ticket?.due_date || "",
  }));
  const [comments, setComments] = useState([]);
  const [activity, setActivity] = useState([]);
  const [comment, setComment] = useState("");
  const [preview, setPreview] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const isNew = !ticket?.id;

  useEffect(() => {
    if (!ticket?.id) return;
    Promise.all([api.comments(ticket.id), api.activity(ticket.id)])
      .then(([commentData, activityData]) => {
        setComments(commentData.results || commentData);
        setActivity(activityData.results || activityData);
      })
      .catch((requestError) => notify(requestError.message, "error"));
  }, [ticket, notify]);

  async function save(event) {
    event.preventDefault();
    if (!form.title.trim()) return setError("Give this issue a title.");
    setBusy(true);
    setError("");
    try {
      await onSave({
        ...form,
        title: form.title.trim(),
        project: project.id,
        assignee_id: form.assignee_id ? Number(form.assignee_id) : null,
        due_date: form.due_date || null,
      });
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setBusy(false);
    }
  }

  async function addComment(event) {
    event.preventDefault();
    if (!comment.trim()) return;
    try {
      const saved = await api.addComment(ticket.id, comment.trim());
      setComments([...comments, saved]);
      setComment("");
    } catch (requestError) {
      notify(requestError.message, "error");
    }
  }

  return (
    <div className="modal-backdrop" onMouseDown={(event) => event.target === event.currentTarget && onClose()}>
      <section className="ticket-dialog" role="dialog" aria-modal="true" aria-labelledby="dialog-title">
        <header className="dialog-header">
          <div className="dialog-breadcrumb"><span>{project.name}</span><span>/</span><span>{isNew ? "New issue" : `ISSUE-${ticket.id}`}</span></div>
          <button className="icon-button" onClick={onClose} aria-label="Close dialog"><X size={19} /></button>
        </header>
        <div className="dialog-content">
          <form className="ticket-edit" onSubmit={save}>
            <input
              id="dialog-title"
              className="ticket-title-input"
              placeholder="Issue title"
              autoFocus
              value={form.title}
              onChange={(event) => setForm({ ...form, title: event.target.value })}
            />
            <div className="field-label-row"><label htmlFor="description">Description</label><button type="button" className="text-button" onClick={() => setPreview(!preview)}>{preview ? "Edit markdown" : "Preview"}</button></div>
            {preview ? (
              <div className="markdown-preview"><ReactMarkdown remarkPlugins={[remarkGfm]}>{form.description || "_Nothing to preview yet._"}</ReactMarkdown></div>
            ) : (
              <textarea
                id="description"
                className="description-input"
                rows="8"
                placeholder={"Add context, repro steps, or code…\n\n```js\n// Markdown is supported\n```"}
                value={form.description}
                onChange={(event) => setForm({ ...form, description: event.target.value })}
              />
            )}
            {error && <div className="form-error"><AlertCircle size={15} />{error}</div>}
            <div className="dialog-actions">
              <button className="button button-primary" disabled={busy}>{busy ? "Saving…" : isNew ? "Create issue" : "Save changes"}<Check size={15} /></button>
              {!isNew && project.role === "admin" && <button className="button button-danger-ghost" type="button" onClick={() => onDelete(ticket)}>Delete issue</button>}
            </div>
          </form>
          <aside className="ticket-properties">
            <label>Status<select value={form.status} onChange={(event) => setForm({ ...form, status: event.target.value })}>{COLUMNS.map((column) => <option key={column.id} value={column.id}>{column.title}</option>)}</select></label>
            <label>Priority<select value={form.priority} onChange={(event) => setForm({ ...form, priority: event.target.value })}>{PRIORITIES.map((priority) => <option key={priority} value={priority}>{priority[0].toUpperCase() + priority.slice(1)}</option>)}</select></label>
            <label>Type<select value={form.issue_type} onChange={(event) => setForm({ ...form, issue_type: event.target.value })}>{Object.keys(TYPE_ICON).map((type) => <option key={type} value={type}>{type[0].toUpperCase() + type.slice(1)}</option>)}</select></label>
            <label>Assignee<select value={form.assignee_id} onChange={(event) => setForm({ ...form, assignee_id: event.target.value })}><option value="">Unassigned</option>{members.map(({ user }) => <option value={user.id} key={user.id}>{user.display_name}</option>)}</select></label>
            <label>Due date<input type="date" value={form.due_date} onChange={(event) => setForm({ ...form, due_date: event.target.value })} /></label>
            {!isNew && <div className="dialog-timeline"><div className="timeline-title"><MessageCircle size={14} /> Discussion <span>{comments.length}</span></div>
              <div className="comment-list">{comments.map((entry) => <article className="comment-item" key={entry.id}><Avatar user={entry.author} size="avatar-small" /><div><strong>{entry.author.display_name}</strong><time>{new Date(entry.created_at).toLocaleString()}</time><p>{entry.body}</p></div></article>)}</div>
              <form className="comment-form" onSubmit={addComment}><textarea rows="2" value={comment} onChange={(event) => setComment(event.target.value)} placeholder="Write a comment…" /><button className="button button-dark" disabled={!comment.trim()}><ArrowUpRight size={15} />Send</button></form>
              <div className="timeline-title activity-heading"><ActivityIcon size={14} /> Activity <span>{activity.length}</span></div>
              <div className="activity-list">{activity.map((entry) => <div className="activity-item" key={entry.id}><span className="activity-dot" /><p><strong>{entry.actor?.display_name || "A teammate"}</strong> {entry.field === "created" ? "created this issue" : `changed ${entry.field} from ${entry.old_value} to ${entry.new_value}`}</p><time>{new Date(entry.created_at).toLocaleDateString()}</time></div>)}</div>
            </div>}
          </aside>
        </div>
      </section>
    </div>
  );
}

function WorkspaceDialog({ project, onClose, onCreate, onAdded, notify }) {
  const [members, setMembers] = useState([]);
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [email, setEmail] = useState("");
  const [role, setRole] = useState("developer");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (project) api.members(project.id).then((data) => setMembers(data.results || data)).catch((e) => notify(e.message, "error"));
  }, [project, notify]);

  async function submit(event) {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      if (!project) await onCreate({ name, description });
      else {
        const added = await api.addMember(project.id, { email, role });
        setMembers([...members, added]);
        setEmail("");
        onAdded();
      }
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="modal-backdrop" onMouseDown={(event) => event.target === event.currentTarget && onClose()}>
      <section className="small-dialog" role="dialog" aria-modal="true">
        <header className="dialog-header"><div><span className="eyebrow">{project ? "TEAM SETTINGS" : "NEW WORKSPACE"}</span><h2>{project ? "Your project team" : "Create a project"}</h2></div><button className="icon-button" onClick={onClose}><X size={18} /></button></header>
        {project && <div className="member-list">{members.map((entry) => <div className="member-row" key={entry.id}><Avatar user={entry.user} /><div><strong>{entry.user.display_name}</strong><span>{entry.user.email}</span></div><span className={`role-tag ${entry.role}`}>{entry.role}</span></div>)}</div>}
        {(!project || project.role === "admin") && <form className="workspace-form" onSubmit={submit}>
          {project ? <><label>Email address<input type="email" required value={email} onChange={(event) => setEmail(event.target.value)} placeholder="teammate@company.com" /></label><label>Role<select value={role} onChange={(event) => setRole(event.target.value)}><option value="developer">Developer</option><option value="admin">Project admin</option></select></label><p className="helper-text">Members need to create an account before you can add them.</p></> :
            <><label>Project name<input autoFocus required value={name} onChange={(event) => setName(event.target.value)} placeholder="e.g. Mobile app" /></label><label>Description<textarea rows="3" value={description} onChange={(event) => setDescription(event.target.value)} placeholder="What is this team working on?" /></label></>}
          {error && <div className="form-error"><AlertCircle size={15} />{error}</div>}
          <button className="button button-primary button-wide" disabled={busy}>{busy ? "Saving…" : project ? "Add teammate" : "Create project"}<ArrowUpRight size={16} /></button>
        </form>}
      </section>
    </div>
  );
}

function App() {
  const [authenticated, setAuthenticated] = useState(Boolean(localStorage.getItem("shipboard-access")));
  const [user, setUser] = useState(null);
  const [projects, setProjects] = useState([]);
  const [project, setProject] = useState(null);
  const [tickets, setTickets] = useState([]);
  const [analytics, setAnalytics] = useState(null);
  const [query, setQuery] = useState("");
  const [filters, setFilters] = useState({ priority: "", assignee: "" });
  const [activeView, setActiveView] = useState("board");
  const [projectActivity, setProjectActivity] = useState([]);
  const [filterOpen, setFilterOpen] = useState(false);
  const [modal, setModal] = useState(null);
  const [ticketDialog, setTicketDialog] = useState(undefined);
  const [toast, setToast] = useState(null);
  const [loading, setLoading] = useState(true);

  const notify = useCallback((message, type = "success") => {
    setToast({ message, type });
    window.setTimeout(() => setToast(null), 3600);
  }, []);

  useEffect(() => {
    const logout = () => setAuthenticated(false);
    window.addEventListener("shipboard:logout", logout);
    return () => window.removeEventListener("shipboard:logout", logout);
  }, []);

  const refreshProjects = useCallback(async () => {
    const data = await api.projects();
    const items = data.results || data;
    setProjects(items);
    setProject((active) => items.find((item) => item.id === active?.id) || items[0] || null);
    return items;
  }, []);

  const refreshBoard = useCallback(async (activeProject = project, activeFilters = filters, search = query) => {
    if (!activeProject) return;
    const params = new URLSearchParams({ project: activeProject.id });
    if (activeFilters.priority) params.set("priority", activeFilters.priority);
    if (activeFilters.assignee) params.set("assignee", activeFilters.assignee);
    if (search.trim()) params.set("search", search.trim());
    const [ticketsData, analyticsData] = await Promise.all([
      api.tickets(params.toString()),
      api.analytics(activeProject.id),
    ]);
    setTickets(ticketsData.results || ticketsData);
    setAnalytics(analyticsData);
  }, [project, filters, query]);

  useEffect(() => {
    if (!authenticated) {
      setLoading(false);
      return;
    }
    let active = true;
    setLoading(true);
    refreshProjects()
      .catch((error) => {
        if (error.status === 401) return;
        notify(error.message, "error");
      })
      .finally(() => active && setLoading(false));
    return () => { active = false; };
  }, [authenticated, refreshProjects, notify]);

  useEffect(() => {
    if (!authenticated || !project) return;
    refreshBoard(project, filters, query).catch((error) => notify(error.message, "error"));
  }, [authenticated, project, filters, query, refreshBoard, notify]);

  useEffect(() => {
    if (!authenticated || !project || activeView !== "activity") return;
    api.projectActivity(project.id)
      .then((data) => setProjectActivity(data.results || data))
      .catch((error) => notify(error.message, "error"));
  }, [authenticated, project, activeView, notify]);

  useEffect(() => {
    if (authenticated) api.currentUser().then(setUser).catch((error) => notify(error.message, "error"));
  }, [authenticated, notify]);

  const members = project?.members || [];
  const currentMember = members.find((entry) => entry.user.username === user?.username);
  const role = project?.role || currentMember?.role || "developer";
  const visibleTickets = useMemo(() => tickets, [tickets]);
  const sensors = useSensors(
    useSensor(PointerSensor, { activationConstraint: { distance: 5 } }),
    useSensor(KeyboardSensor, { coordinateGetter: sortableKeyboardCoordinates }),
  );
  const grouped = useMemo(
    () => Object.fromEntries(COLUMNS.map((column) => [column.id, [...visibleTickets.filter((ticket) => ticket.status === column.id)].sort((a, b) => a.order - b.order)])),
    [visibleTickets],
  );

  async function createProject(body) {
    const created = await api.createProject(body);
    const data = await api.projects();
    const items = data.results || data;
    setProjects(items);
    setProject(items.find((item) => item.id === created.id) || created);
    setModal(null);
    notify("Your project is ready.");
  }

  async function saveTicket(body) {
    const isNew = !ticketDialog?.id;
    if (isNew) await api.createTicket(body);
    else await api.updateTicket(ticketDialog.id, body);
    setTicketDialog(undefined);
    await refreshBoard(project, filters, query);
    notify(isNew ? "Issue created." : "Changes saved.");
  }

  async function deleteTicket(ticket) {
    if (!window.confirm(`Delete "${ticket.title}"? This also removes its comments and activity.`)) return;
    try {
      await api.deleteTicket(ticket.id);
      setTicketDialog(undefined);
      await refreshBoard();
      notify("Issue deleted.");
    } catch (error) {
      notify(error.message, "error");
    }
  }

  async function dragEnd(event) {
    const { active, over } = event;
    if (!over || String(active.id) === String(over.id)) return;
    const moving = tickets.find((ticket) => String(ticket.id) === String(active.id));
    const overTicket = tickets.find((ticket) => String(ticket.id) === String(over.id));
    if (!moving) return;
    const targetStatus = over.data.current?.status || overTicket?.status || moving.status;
    const sourceCards = grouped[moving.status].filter((ticket) => ticket.id !== moving.id);
    const targetCards = targetStatus === moving.status
      ? sourceCards
      : [...grouped[targetStatus]];
    const targetIndex = overTicket
      ? Math.max(0, targetCards.findIndex((ticket) => ticket.id === overTicket.id))
      : targetCards.length;
    const nextTarget = [...targetCards];
    nextTarget.splice(targetIndex, 0, { ...moving, status: targetStatus });
    const next = tickets.map((ticket) => {
      if (ticket.id === moving.id) return { ...ticket, status: targetStatus, order: targetIndex };
      if (ticket.status === targetStatus) {
        const index = nextTarget.findIndex((entry) => entry.id === ticket.id);
        return index >= 0 ? { ...ticket, order: index } : ticket;
      }
      return ticket;
    });
    setTickets(next);
    try {
      await api.updateTicket(moving.id, { status: targetStatus, order: targetIndex });
      await refreshBoard(project, filters, query);
    } catch (error) {
      notify(`Could not move issue: ${error.message}`, "error");
      await refreshBoard(project, filters, query);
    }
  }

  function signOut() {
    clearTokens();
    setAuthenticated(false);
    setProjects([]);
    setProject(null);
    setUser(null);
  }

  if (!authenticated) return <AuthScreen onLogin={() => setAuthenticated(true)} />;
  if (loading) return <div className="loading-screen"><span className="brand-mark"><Layers3 size={18} /></span><span>Opening your workspace…</span></div>;

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <a className="brand" href="#"><span className="brand-mark"><Layers3 size={18} /></span><span>shipboard</span></a>
        <div className="workspace-switcher">
          <span className="workspace-icon">{project?.name?.slice(0, 1).toUpperCase() || "S"}</span>
          <span className="workspace-name">{project?.name || "Your workspace"}<small>Workspace</small></span>
          <ChevronDown size={15} />
        </div>
        <div className="sidebar-label">WORKSPACE</div>
        <nav className="side-nav">
          <button className="nav-item active"><Layers3 size={17} />Projects<span className="nav-count">{projects.length}</span></button>
        </nav>
        <div className="sidebar-label project-label">YOUR PROJECTS<button className="icon-button tiny" onClick={() => setModal({ type: "project" })} aria-label="Create project"><Plus size={15} /></button></div>
        <nav className="side-nav project-nav">
          {projects.map((item, index) => <button key={item.id} className={`nav-item ${item.id === project?.id ? "selected" : ""}`} onClick={() => setProject(item)}><span className={`project-dot color-${index % 4}`} />{item.name}</button>)}
          <button className="nav-item add-project" onClick={() => setModal({ type: "project" })}><Plus size={15} />New project</button>
        </nav>
        <div className="sidebar-bottom">
          <div className="sidebar-tip"><span><Sparkles size={14} />A small tip</span><p>Clear titles make the best handoffs. Name the outcome, not just the task.</p></div>
          <button className="profile-button" onClick={signOut}><Avatar user={user} /><span>{user?.display_name || user?.username}<small>Signed in · {role}</small></span><LogOut size={15} /></button>
        </div>
      </aside>
      <main className="main-area">
        <header className="topbar">
          <div className="breadcrumbs"><span>Projects</span><span>/</span><strong>{project?.name || "No project selected"}</strong><ChevronDown size={14} /></div>
          <div className="topbar-right">
            <button className="team-stack" onClick={() => project && setModal({ type: "team" })} aria-label="Manage project members">{members.slice(0, 4).map(({ user: member }) => <Avatar key={member.id} user={member} />)}<span className="team-more"><UsersRound size={14} /></span></button>
            {role === "admin" && <button className="button button-outline" onClick={() => setModal({ type: "team" })}><UsersRound size={15} />Invite</button>}
            <button className="profile-mini" onClick={signOut}><Avatar user={user} /></button>
          </div>
        </header>
        {!project ? (
          <div className="no-project"><div className="no-project-icon"><Layers3 size={24} /></div><h1>Your first project starts here.</h1><p>Create a workspace for the team, then invite people to start tracking work.</p><button className="button button-primary" onClick={() => setModal({ type: "project" })}><Plus size={16} />Create a project</button></div>
        ) : (
          <div className="workspace-content">
            <div className="page-heading">
              <div><div className="eyebrow"><span className="live-dot" /> TEAM WORKSPACE <span className="heading-divider">/</span> {project.role === "admin" ? "PROJECT ADMIN" : "DEVELOPER"}</div><h1>{project.name}<button className="heading-menu" onClick={() => setModal({ type: "team" })}><ChevronDown size={17} /></button></h1><p>{project.description || "A shared place for your team’s work."}</p></div>
              <button className="button button-primary create-button" onClick={() => setTicketDialog(null)}><Plus size={16} />Create issue</button>
            </div>
            <section className="stats-row" aria-label="Project analytics">
              <div className="stat-card"><span className="stat-icon icon-open"><Bug size={16} /></span><span className="stat-label">OPEN BUGS</span><strong>{analytics?.open_bugs ?? "—"}</strong><small>Need a fix</small></div>
              <div className="stat-card"><span className="stat-icon icon-resolved"><CheckCheck size={16} /></span><span className="stat-label">RESOLVED</span><strong>{analytics?.resolved_bugs ?? "—"}</strong><small>Shipped fixes</small></div>
              <div className="stat-card priority-stat"><span className="stat-icon icon-critical"><Zap size={16} /></span><span className="stat-label">CRITICAL</span><strong>{analytics?.by_priority?.critical ?? "—"}</strong><small>Across all issues</small></div>
              <div className="stat-card"><span className="stat-icon icon-overdue"><Clock3 size={16} /></span><span className="stat-label">OVERDUE</span><strong>{analytics?.overdue ?? "—"}</strong><small>Past their due date</small></div>
              <div className="priority-breakdown"><span>PRIORITY MIX</span>{PRIORITIES.map((priority) => <div key={priority}><i className={`priority-swatch ${priority}`} /><span>{priority}</span><strong>{analytics?.by_priority?.[priority] ?? 0}</strong></div>)}</div>
            </section>
            <div className="board-toolbar">
              <div className="view-tabs"><button className={`view-tab ${activeView === "board" ? "active" : ""}`} onClick={() => setActiveView("board")}><Layers3 size={15} />Board</button><button className={`view-tab ${activeView === "activity" ? "active" : ""}`} onClick={() => setActiveView("activity")}><ActivityIcon size={15} />Activity</button></div>
              {activeView === "board" && <div className="board-controls">
                <label className="search-box"><Search size={16} /><input placeholder="Search issues…" value={query} onChange={(event) => setQuery(event.target.value)} /><kbd>⌘ K</kbd></label>
                <div className="filter-wrap">
                  <button className={`button button-outline filter-button ${filters.priority || filters.assignee ? "filter-active" : ""}`} onClick={() => setFilterOpen(!filterOpen)}><Filter size={15} />Filter{(filters.priority || filters.assignee) && <span className="filter-dot" />}</button>
                  {filterOpen && <div className="filter-popover"><div className="popover-heading">Filter issues<button className="icon-button tiny" onClick={() => setFilterOpen(false)}><X size={14} /></button></div><label>Priority<select value={filters.priority} onChange={(event) => setFilters({ ...filters, priority: event.target.value })}><option value="">All priorities</option>{PRIORITIES.map((priority) => <option value={priority} key={priority}>{priority}</option>)}</select></label><label>Assignee<select value={filters.assignee} onChange={(event) => setFilters({ ...filters, assignee: event.target.value })}><option value="">Anyone</option><option value="me">Assigned to me</option><option value="unassigned">Unassigned</option></select></label><button className="text-button clear-filter" onClick={() => setFilters({ priority: "", assignee: "" })}>Clear filters</button></div>}
                </div>
                <button className="icon-button sort-button" title="Issues are grouped by status and sorted by board order"><ArrowDownWideNarrow size={16} /></button>
              </div>}
            </div>
            {activeView === "board" ? <>
              <DndContext sensors={sensors} collisionDetection={closestCorners} onDragEnd={dragEnd}>
                <div className="kanban-board">
                  {COLUMNS.map((column) => <BoardColumn key={column.id} column={column} tickets={grouped[column.id] || []} onOpen={setTicketDialog} onCreate={(status) => setTicketDialog({ draft: true, status })} />)}
                </div>
              </DndContext>
              <footer className="board-footer"><span><span className="live-dot" /> Everything is up to date</span><span>{tickets.length} issue{tickets.length === 1 ? "" : "s"} · Drag to move between stages</span></footer>
            </> : <section className="activity-feed">
              <header><span><ActivityIcon size={16} /> Project activity</span><small>Recent changes across {project.name}</small></header>
              {projectActivity.length ? projectActivity.map((entry) => <article className="feed-entry" key={entry.id}>
                <Avatar user={entry.actor} />
                <div><p><strong>{entry.actor?.display_name || "A teammate"}</strong> {entry.field === "created" ? "created" : `changed ${entry.field} from ${entry.old_value} to ${entry.new_value}`} <b>{entry.ticket_title}</b></p><time>{new Date(entry.created_at).toLocaleString()}</time></div>
              </article>) : <div className="feed-empty"><ActivityIcon size={19} /><p>No issue activity yet.</p><span>Changes to status, priority, and assignee will show up here.</span></div>}
            </section>}
          </div>
        )}
      </main>
      {ticketDialog !== undefined && project && <TicketDialog key={ticketDialog?.id || `new-${ticketDialog?.status || "backlog"}`} ticket={ticketDialog || null} project={{ ...project, role }} members={members} onClose={() => setTicketDialog(undefined)} onSave={saveTicket} onDelete={deleteTicket} notify={notify} />}
      {modal && <WorkspaceDialog key={modal.type} project={modal.type === "team" ? project : null} onClose={() => setModal(null)} onCreate={createProject} onAdded={() => refreshProjects().then(() => refreshBoard())} notify={notify} />}
      {toast && <div className={`toast ${toast.type}`}><span>{toast.type === "error" ? <AlertCircle size={16} /> : <Check size={16} />}</span>{toast.message}</div>}
    </div>
  );
}

export default App;
