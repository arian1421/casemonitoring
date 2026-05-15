# User Registration Approval System - Setup Guide

## Overview
Your application now has a complete user registration approval system where admins can accept or reject new user registrations.

## Features Enabled

### 1. **User Registration Flow**
- New users can register on the login page (Create Account tab)
- Registrations are stored with status "Pending" 
- Users cannot login until their registration is approved
- Users can select their role (Admin or User) during registration

### 2. **Admin Approval Interface**
Two ways for admins to approve/reject registrations:

#### **Option A: Web Interface (Recommended for Quick Approval)**
1. Login as an admin/superuser
2. Click **"User Approvals"** in the left sidebar
3. See three tabs:
   - **Pending**: New registrations awaiting approval
   - **Approved**: Already approved users
   - **Rejected**: Rejected registrations with reasons

4. **Approve a Registration**:
   - Click the **Approve** button
   - A confirmation dialog will appear
   - User account is automatically created with the registered email and password

5. **Reject a Registration**:
   - Click the **Reject** button
   - Enter a rejection reason (required)
   - Registration is marked as rejected

#### **Option B: Django Admin Panel**
1. Go to `/admin/`
2. Login as superuser
3. Navigate to **User Registrations**
4. View all registrations sorted by creation date
5. **Bulk Actions Available**:
   - Select multiple registrations
   - Choose "Approve selected registrations" or "Reject selected registrations"
   - Click Go

### 3. **Automatic Username Generation**
When approving a registration:
- Username is automatically generated from the email (e.g., "john" from "john@example.com")
- If username exists, a counter is appended (john1, john2, etc.)
- Password is securely hashed using Django's authentication system

### 4. **Audit Trail**
Each registration record shows:
- Applicant name and email
- Applied date and time
- Role requested (Admin/User)
- Approval status
- Approved/rejected by (admin username)
- Approval/rejection timestamp
- Rejection reason (if applicable)

## Database Structure

The `UserRegistration` model stores:
```
- name: Applicant's full name
- email: Email address (unique)
- role: Requested role (Admin/User)
- password: Hashed password
- status: pending/approved/rejected
- created_at: Registration timestamp
- approved_by: Admin who approved (ForeignKey to User)
- approved_at: Approval timestamp
- rejection_reason: Reason for rejection (if rejected)
```

## Files Modified

1. **admin.py** - Registered UserRegistration with custom admin interface and bulk actions
2. **dashboard.html** - Added "User Approvals" link in navigation (visible to superusers only)
3. **pending_registrations.html** - Web interface for approvals (already existed, now linked in nav)

## How to Use

### For New Users:
1. Go to the login page
2. Click "Create Account"
3. Fill in: Name, Email, Role, Password
4. Submit registration
5. Wait for admin approval
6. Once approved, can login with email and password

### For Admins:
1. Login to dashboard
2. Click **"User Approvals"** in sidebar (only visible to superusers)
3. Review pending registrations
4. Approve or reject with optional reason
5. View history in Approved/Rejected tabs
6. Or use Django Admin at `/admin/` for bulk operations

## Security Features

✅ CSRF protection on all forms
✅ Password hashing via Django's create_user()
✅ Email uniqueness enforced
✅ Superuser-only access to approvals
✅ Audit trail of who approved/rejected and when
✅ Rejection reasons recorded for transparency

## Status Workflow

```
Registration Submit
       ↓
   Pending (awaiting approval)
       ↓
   ┌───┴────┐
   ↓        ↓
Approved   Rejected
   ↓
User Created
Login Enabled
```

## Troubleshooting

**Q: I don't see "User Approvals" link**
A: Make sure you're logged in as a superuser. This link is only visible to superusers.

**Q: Can't approve user**
A: Ensure the email is unique and hasn't been registered before.

**Q: User can't login after approval**
A: Verify the status shows "Approved" and approved_at has a timestamp.

**Q: Need to make existing user an admin?**
A: Use Django Admin (`/admin/`) → Users → select user → change "Staff status" and/or "Superuser status"

## Next Steps

1. Create a superuser if you haven't already:
   ```
   python manage.py createsuperuser
   ```

2. Test the registration flow:
   - Visit login page
   - Register as a test user
   - Approve from admin panel
   - Try logging in

3. Customize emails (optional):
   - Add email notifications when user is approved/rejected
   - Send welcome email with username to new approved users

