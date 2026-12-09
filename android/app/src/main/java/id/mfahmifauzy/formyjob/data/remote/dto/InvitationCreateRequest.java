package id.mfahmifauzy.formyjob.data.remote.dto;

import java.util.List;

public class InvitationCreateRequest {
    public String email;
    public List<String> team_workspace_ids;

    public InvitationCreateRequest(
            String email,
            List<String> teamWorkspaceIds
    ) {
        this.email = email;
        this.team_workspace_ids = teamWorkspaceIds;
    }
}
