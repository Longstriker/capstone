function toggleCreateRaid(guildId) {
    const form = document.getElementById(`create-raid-${guildId}`);
    form.classList.toggle('hidden');
}