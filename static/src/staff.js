const app = Vue.createApp({

    delimiters: ['[[', ']]'],

    data(){
        return{
            sidebarOpen: false,
            activeMenu: "dashboard",
            expandedTrek: null,

            totalAssignedTreks: 0,
            totalParticipants: 0,
            ongoingAssignedTreks: 0,

            assigned_treks: [],
            participants: [],

            profile: {
                name: "",
                email: "",
                contact: ""
            },

            update_trek: typeof update_trek !== "undefined" ? update_trek : null
        }
    },

    mounted(){
        fetch('/staff/data')
        .then(res => res.json())
        .then(data => {
            this.totalAssignedTreks = data.total_assignedTreks,
            this.totalParticipants = data.total_participants,
            this.ongoingAssignedTreks = data.ongoing_assignedTreks

            this.assigned_treks = data.assigned_treks

            this.profile = data.profile
        });
    },

    methods: {

        toggleSideBar(){
            this.sidebarOpen = !this.sidebarOpen;
        },

        setMenu(menu){
            this.activeMenu = menu;
        },

        askTrek(TID){
            window.location.href = `/staff/ask_trek?tid=${TID}`
        },

        updateTrek(){
            fetch('/staff/update_trek',{
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    TID: this.update_trek.ID,
                    STATUS: this.update_trek.STATUS
                })
            })
            .then(res => res.json())
            .then(data => {
                if (data.success === true) {
                    alert("trek status changed successfully!")
                }
                else{
                    alert("failed to update the status of trek!")
                }
                window.location.href = `/staff`
            })
        },

        getParticipants(TID){
            if (this.expandedTrek === TID) {
                this.expandedTrek = null
                return
            }

            fetch(`/staff/participants?tid=${TID}`)
            .then(res => res.json())
            .then(data => {
                if (data.success === true) {
                    this.participants = data.participants
                    this.expandedTrek = TID
                }
            })
        },

        updateProfile(){
            fetch('/staff/profile', {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    profile: this.profile
                })
            })
            .then(res => res.json())
            .then(data => {
                if (data.success === true){
                    alert("profile changed successfully!")
                    this.profile = data.profile
                }
                else{
                    alert("failed to change the profile!")
                }
            })
        }
    }

})

app.mount("#app")