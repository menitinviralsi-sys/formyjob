# TUNTAS UI/UX Guidelines

## Technology

- Android Java
- XML layouts
- Material Design
- MVVM

## Experience principles

- Use a clear Pekerjaan (Matter), Tugas (Task), owner, status, priority, and deadline hierarchy.
- Preserve context across detail, edit, approval, and Tindak Lanjut flows.
- Keep primary actions discoverable and destructive actions confirmed.
- Support personal and team workspaces without ambiguous switching.
- Preserve data and in-progress edits during offline use.

## Required states

Every feature screen must support:

- Loading
- Empty
- Success
- Error
- Offline or pending synchronization when relevant
- Permission-denied behavior

## Accessibility

- Meaningful content descriptions
- Minimum touch target sizes
- Readable contrast
- Screen-reader labels
- No information conveyed by color alone

The Java/XML foundation exists, but TUNTAS feature UI remains unimplemented. This guidelines document defines future feature state and navigation requirements.

## MVP navigation proposal

### Main navigation

- Dashboard
- Pekerjaan
- Tindak Lanjut
- Workspace switcher
- Profile/settings

The navigation must always show the active workspace context and allow switching to Personal Workspace or any authorized Team Workspace.

### Secondary navigation

- Personal workspace
- Team workspace selector
- Assigned to me
- Overdue
- Sync status

### Detail screens

- Detail Pekerjaan
- Task detail
- Detail Tindak Lanjut
- Activity timeline

### Create/edit flows

- Buat/Edit Pekerjaan
- Assign owner and collaborators
- Buat/Edit Tugas
- Jadwalkan/Edit Tindak Lanjut
- Completion/reopen confirmation

### Administrative screens

Administrative UI is deferred until after authentication and authorization. It includes workspace members, user management, workspace settings, analytics, and synchronization management.
