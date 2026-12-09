package id.mfahmifauzy.formyjob.data.remote.dto;

import java.util.ArrayList;
import java.util.List;

public class OrganizationPositionDto {
    public String workspace_id;
    public String organization_position;
    public String workspace_role;
    public boolean can_invite_manager;
    public boolean can_invite_spv;
    public boolean can_invite_staff;
    public boolean can_manage_personnel;

    public List<String> getAllowedInvitationTypes() {
        List<String> invitationTypes = new ArrayList<>();
        if (can_invite_manager) {
            invitationTypes.add("MANAGER");
        }
        if (can_invite_spv) {
            invitationTypes.add("SPV");
        }
        if (can_invite_staff) {
            invitationTypes.add("STAFF");
        }
        return invitationTypes;
    }
}
